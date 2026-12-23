from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=1),
}

with DAG(
    'elt_and_dbt',
    default_args=default_args,
    description='Copy the source database, then build and test the dbt models',
    start_date=datetime(2023, 10, 28),
    schedule='@daily',
    catchup=False,
) as dag:

    copy_database = BashOperator(
        task_id='run_elt_script',
        bash_command='python /opt/airflow/elt_script/elt_script.py',
    )

    # "dbt build" runs each model and then its tests
    dbt_build = BashOperator(
        task_id='dbt_build',
        bash_command=(
            '/home/airflow/dbt-venv/bin/dbt build '
            '--project-dir /opt/dbt --profiles-dir /opt/dbt'
        ),
    )

    copy_database >> dbt_build
