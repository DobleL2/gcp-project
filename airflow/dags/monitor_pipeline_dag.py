"""
DAG de monitoreo del pipeline de Dataflow.
Verifica que el pipeline esté ejecutándose correctamente.
"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.google.cloud.hooks.dataflow import DataflowHook
from datetime import datetime, timedelta
import os

PROJECT_ID = os.getenv("PROJECT_ID", "tu-proyecto-gcp")
REGION = os.getenv("REGION", "us-central1")

default_args = {
    'owner': 'data-engineering',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'monitor_dataflow_pipeline',
    default_args=default_args,
    description='Monitorea el estado del pipeline de Dataflow',
    schedule_interval=timedelta(minutes=15),
    catchup=False,
)

def check_dataflow_jobs(**context):
    """Verifica que haya jobs de Dataflow activos."""
    hook = DataflowHook()
    
    jobs = hook.list_jobs(
        project_id=PROJECT_ID,
        location=REGION,
        job_state='JOB_STATE_RUNNING'
    )
    
    if not jobs:
        print("⚠️ No hay jobs de Dataflow ejecutándose")
        # Aquí podrías enviar una alerta
    else:
        print(f"✅ {len(jobs)} job(s) de Dataflow activo(s)")
        for job in jobs:
            print(f"   - {job.get('name', 'Unknown')}: {job.get('id', 'Unknown')}")
    
    return len(jobs)

monitor_task = PythonOperator(
    task_id='check_dataflow_status',
    python_callable=check_dataflow_jobs,
    dag=dag,
)

