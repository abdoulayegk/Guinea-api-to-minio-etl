"""
Airflow DAG for MinIO Setup and Initialization
Runs once to setup MinIO buckets and policies
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
import sys
import os

# Add scripts directory to path
sys.path.insert(0, '/opt/airflow/scripts')

# Default arguments
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 3,
    'retry_delay': timedelta(minutes=2),
}


def setup_minio():
    """Initialize MinIO buckets"""
    try:
        from minio import Minio
        from minio.error import S3Error
        
        # Get MinIO configuration from environment
        minio_endpoint = os.getenv('MINIO_ENDPOINT', 'minio:9000')
        minio_access_key = os.getenv('MINIO_ACCESS_KEY', 'minioadmin')
        minio_secret_key = os.getenv('MINIO_SECRET_KEY', 'minioadmin123')
        bucket_name = os.getenv('MINIO_BUCKET', 'weather-data')
        
        print(f"Connecting to MinIO at {minio_endpoint}")
        
        # Initialize MinIO client
        client = Minio(
            minio_endpoint,
            access_key=minio_access_key,
            secret_key=minio_secret_key,
            secure=False
        )
        
        # Check if bucket exists, create if it doesn't
        if not client.bucket_exists(bucket_name):
            print(f"Creating bucket: {bucket_name}")
            client.make_bucket(bucket_name)
            print(f"Bucket '{bucket_name}' created successfully")
        else:
            print(f"Bucket '{bucket_name}' already exists")
        
        print("MinIO initialization completed successfully")
        
    except Exception as e:
        print(f"Error initializing MinIO: {e}")
        raise


def test_minio_connection():
    """Test MinIO connection and list buckets"""
    try:
        from minio import Minio
        
        minio_endpoint = os.getenv('MINIO_ENDPOINT', 'minio:9000')
        minio_access_key = os.getenv('MINIO_ACCESS_KEY', 'minioadmin')
        minio_secret_key = os.getenv('MINIO_SECRET_KEY', 'minioadmin123')
        
        client = Minio(
            minio_endpoint,
            access_key=minio_access_key,
            secret_key=minio_secret_key,
            secure=False
        )
        
        buckets = client.list_buckets()
        print("Available buckets:")
        for bucket in buckets:
            print(f"  - {bucket.name} (created: {bucket.creation_date})")
        
        print("MinIO connection test successful")
        
    except Exception as e:
        print(f"Error testing MinIO connection: {e}")
        raise


# Create DAG
with DAG(
    'minio_setup',
    default_args=default_args,
    description='Initialize MinIO object storage for weather data',
    schedule_interval=None,  # Manual trigger only
    catchup=False,
    tags=['setup', 'minio', 'initialization'],
) as dag:
    
    setup_task = PythonOperator(
        task_id='setup_minio_buckets',
        python_callable=setup_minio,
        doc_md="""
        ## Setup MinIO Buckets
        
        This task creates the necessary buckets in MinIO for storing weather data.
        - Creates 'weather-data' bucket if it doesn't exist
        - Configures appropriate access policies
        """
    )
    
    test_task = PythonOperator(
        task_id='test_minio_connection',
        python_callable=test_minio_connection,
        doc_md="""
        ## Test MinIO Connection
        
        This task verifies that MinIO is properly configured and accessible.
        - Lists all available buckets
        - Verifies connection credentials
        """
    )
    
    # Set task dependencies
    setup_task >> test_task
