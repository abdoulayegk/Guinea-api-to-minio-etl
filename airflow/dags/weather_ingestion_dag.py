"""
Airflow DAG for Weather Data Ingestion
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook
import sys
import os

# Add scripts directory to path
sys.path.insert(0, '/opt/airflow/scripts')

from fetch_weather_data import OpenWeatherAPI
from ingest_to_postgres import WeatherDataIngestor
from save_to_parquet import ParquetStorage

# Default arguments
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

# Define cities to track (OpenWeatherMap free tier: 1,000 calls/day, 60 calls/minute)
# All major cities/regions of Guinea - format: "City,CountryCode" for better accuracy
CITIES = [
    # National Capital
    "Conakry,GN",      # Conakry Region - Capital city
    
    # Regional Capitals (8 Administrative Regions)
    "Boke,GN",         # Boké Region
    "Faranah,GN",      # Faranah Region
    "Kankan,GN",       # Kankan Region
    "Kindia,GN",       # Kindia Region
    "Labe,GN",         # Labé Region
    "Mamou,GN",        # Mamou Region
    "Nzerekore,GN",    # Nzérékoré Region
    
    # Other Major Cities
    "Kamsar,GN",       # Boké Region - Major port city
    "Siguiri,GN",      # Kankan Region - Mining city
    "Kissidougou,GN",  # Faranah Region
    "Gueckedou,GN",    # Nzérékoré Region
    "Macenta,GN",      # Nzérékoré Region
    "Dabola,GN",       # Faranah Region
    "Pita,GN",         # Mamou Region
    "Dalaba,GN",       # Mamou Region
    "Forecariah,GN",   # Kindia Region
    "Fria,GN",         # Boké Region - Bauxite mining
    "Telimele,GN",     # Kindia Region
    "Kouroussa,GN",    # Kankan Region
]


def fetch_and_transform_weather(**context):
    """Fetch weather data from OpenWeatherMap API and transform it"""
    api = OpenWeatherAPI()
    
    # Fetch data for all cities
    raw_data_list = api.fetch_multiple_locations(CITIES)
    
    # Transform data
    transformed_data = []
    for raw_data in raw_data_list:
        try:
            transformed = api.transform_weather_data(raw_data)
            transformed_data.append(transformed)
        except Exception as e:
            print(f"Error transforming data: {str(e)}")
    
    # Push to XCom for next task
    context['ti'].xcom_push(key='weather_data', value=transformed_data)
    
    return f"Fetched and transformed {len(transformed_data)} weather records"


def save_to_parquet(**context):
    """Save weather data to MinIO as JSON and Parquet"""
    # Get data from XCom
    ti = context['ti']
    weather_data = ti.xcom_pull(key='weather_data', task_ids='fetch_weather_data')
    
    if not weather_data:
        raise ValueError("No weather data found in XCom")
    
    try:
        storage = ParquetStorage()
        results = storage.save_batch(weather_data)
        
        json_count = len(results.get('json_files', []))
        parquet_file = results.get('parquet_file', 'None')
        
        return f"Saved {json_count} JSON files and 1 Parquet file: {parquet_file}"
    except Exception as e:
        print(f"Error saving to MinIO: {str(e)}")
        # Don't fail the DAG if MinIO storage fails
        return f"MinIO storage failed: {str(e)}"


def ingest_to_database(**context):
    """Ingest transformed data into PostgreSQL"""
    # Get data from XCom
    ti = context['ti']
    weather_data = ti.xcom_pull(key='weather_data', task_ids='fetch_weather_data')
    
    if not weather_data:
        raise ValueError("No weather data found in XCom")
    
    # Create ingestor with direct connection parameters
    ingestor = WeatherDataIngestor(
        host="postgres",
        port=5432,
        database="weather_db",
        user="airflow",
        password="airflow"
    )
    
    try:
        ingestor.connect()
        
        # Insert data
        success_count = ingestor.insert_batch_weather_data(weather_data)
        
        ingestor.conn.commit()
        
        return f"Successfully ingested {success_count}/{len(weather_data)} records"
    
    finally:
        ingestor.close()


def check_data_quality(**context):
    """Check data quality after ingestion"""
    postgres_hook = PostgresHook(postgres_conn_id='postgres_default')
    
    # Check for null values in critical fields
    query = """
        SELECT 
            COUNT(*) as total_records,
            COUNT(CASE WHEN location IS NULL THEN 1 END) as null_location,
            COUNT(CASE WHEN temperature IS NULL THEN 1 END) as null_temperature,
            COUNT(CASE WHEN observation_time IS NULL THEN 1 END) as null_obs_time
        FROM raw.weather_data
        WHERE DATE(created_at) = CURRENT_DATE
    """
    
    result = postgres_hook.get_first(query)
    
    total, null_loc, null_temp, null_obs = result
    
    print(f"Data Quality Check:")
    print(f"  Total records today: {total}")
    print(f"  Null locations: {null_loc}")
    print(f"  Null temperatures: {null_temp}")
    print(f"  Null observation times: {null_obs}")
    
    # Fail if too many nulls
    if null_loc > 0 or null_temp > total * 0.1:
        raise ValueError("Data quality check failed: too many null values")
    
    return "Data quality check passed"


# Create DAG
dag = DAG(
    'weather_data_ingestion',
    default_args=default_args,
    description='Fetch and ingest weather data from OpenWeatherMap API',
    schedule_interval='0 0 */3 * *',  # Run every 3 days at midnight
    catchup=False,
    tags=['weather', 'ingestion', 'openweather'],
)

# Define tasks
fetch_task = PythonOperator(
    task_id='fetch_weather_data',
    python_callable=fetch_and_transform_weather,
    provide_context=True,
    dag=dag,
)

save_parquet_task = PythonOperator(
    task_id='save_to_parquet',
    python_callable=save_to_parquet,
    provide_context=True,
    dag=dag,
)

ingest_task = PythonOperator(
    task_id='ingest_to_postgres',
    python_callable=ingest_to_database,
    provide_context=True,
    dag=dag,
)

quality_check_task = PythonOperator(
    task_id='check_data_quality',
    python_callable=check_data_quality,
    provide_context=True,
    dag=dag,
)

# Set task dependencies
# Fetch data, then save to both Parquet/JSON and PostgreSQL in parallel
fetch_task >> [save_parquet_task, ingest_task] >> quality_check_task
