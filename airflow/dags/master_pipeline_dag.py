"""
Master DAG to orchestrate the entire weather data pipeline
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from airflow.operators.python import PythonOperator
from airflow.sensors.external_task import ExternalTaskSensor

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}


def pipeline_start(**context):
    """Log pipeline start"""
    print("=" * 60)
    print("Starting Weather Data Pipeline")
    print(f"Execution Date: {context['execution_date']}")
    print("=" * 60)
    return "Pipeline started"


def pipeline_complete(**context):
    """Log pipeline completion"""
    print("=" * 60)
    print("Weather Data Pipeline Completed Successfully")
    print(f"Execution Date: {context['execution_date']}")
    print("=" * 60)
    return "Pipeline completed"


# Create DAG
dag = DAG(
    'weather_master_pipeline',
    default_args=default_args,
    description='Master pipeline for weather data: ingestion -> transformation -> analytics',
    schedule_interval='0 0 */3 * *',  # Run every 3 days at midnight
    catchup=False,
    tags=['weather', 'master', 'pipeline'],
)

# Define tasks
start_task = PythonOperator(
    task_id='pipeline_start',
    python_callable=pipeline_start,
    provide_context=True,
    dag=dag,
)

# Trigger weather ingestion DAG
trigger_ingestion = TriggerDagRunOperator(
    task_id='trigger_weather_ingestion',
    trigger_dag_id='weather_data_ingestion',
    wait_for_completion=True,
    poke_interval=30,
    dag=dag,
)

# Wait for ingestion to complete (backup sensor)
wait_for_ingestion = ExternalTaskSensor(
    task_id='wait_for_ingestion',
    external_dag_id='weather_data_ingestion',
    external_task_id='check_data_quality',
    timeout=600,
    allowed_states=['success'],
    failed_states=['failed', 'skipped'],
    mode='poke',
    poke_interval=30,
    dag=dag,
)

# Trigger dbt transformation DAG
trigger_transformation = TriggerDagRunOperator(
    task_id='trigger_dbt_transformation',
    trigger_dag_id='dbt_weather_transformation',
    wait_for_completion=True,
    poke_interval=30,
    dag=dag,
)

# Wait for transformation to complete
wait_for_transformation = ExternalTaskSensor(
    task_id='wait_for_transformation',
    external_dag_id='dbt_weather_transformation',
    external_task_id='dbt_test',
    timeout=600,
    allowed_states=['success'],
    failed_states=['failed', 'skipped'],
    mode='poke',
    poke_interval=30,
    dag=dag,
)

complete_task = PythonOperator(
    task_id='pipeline_complete',
    python_callable=pipeline_complete,
    provide_context=True,
    dag=dag,
)

# Set task dependencies
start_task >> trigger_ingestion >> wait_for_ingestion >> trigger_transformation >> wait_for_transformation >> complete_task
