"""
Airflow DAG for dbt Transformations
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "start_date": datetime(2024, 1, 1),
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}


def check_source_data(**context):
    """Check if source data is available"""
    postgres_hook = PostgresHook(postgres_conn_id="postgres_default")

    query = (
        "SELECT COUNT(*) FROM raw.weather_data WHERE DATE(created_at) = CURRENT_DATE"
    )
    result = postgres_hook.get_first(query)

    count = result[0] if result else 0

    if count == 0:
        raise ValueError("No source data available for today")

    print(f"Found {count} records for today")
    return count


# Create DAG
dag = DAG(
    "dbt_weather_transformation",
    default_args=default_args,
    description="Run dbt models to transform weather data",
    schedule_interval="@hourly",  # Run every hour
    catchup=False,
    tags=["weather", "dbt", "transformation"],
)

# Define tasks
check_data_task = PythonOperator(
    task_id="check_source_data",
    python_callable=check_source_data,
    provide_context=True,
    dag=dag,
)

dbt_deps_task = BashOperator(
    task_id="dbt_deps",
    bash_command="cd /opt/airflow/dbt_project && dbt deps --profiles-dir /opt/airflow/dbt_project",
    dag=dag,
)

dbt_seed_task = BashOperator(
    task_id="dbt_seed",
    bash_command="cd /opt/airflow/dbt_project && dbt seed --profiles-dir /opt/airflow/dbt_project",
    dag=dag,
)

dbt_run_task = BashOperator(
    task_id="dbt_run",
    bash_command="cd /opt/airflow/dbt_project && dbt run --profiles-dir /opt/airflow/dbt_project",
    dag=dag,
)

dbt_test_task = BashOperator(
    task_id="dbt_test",
    bash_command="cd /opt/airflow/dbt_project && dbt test --profiles-dir /opt/airflow/dbt_project",
    dag=dag,
)

dbt_docs_generate_task = BashOperator(
    task_id="dbt_docs_generate",
    bash_command="cd /opt/airflow/dbt_project && dbt docs generate --profiles-dir /opt/airflow/dbt_project",
    dag=dag,
)

# Set task dependencies
(
    check_data_task
    >> dbt_deps_task
    >> dbt_seed_task
    >> dbt_run_task
    >> dbt_test_task
    >> dbt_docs_generate_task
)
