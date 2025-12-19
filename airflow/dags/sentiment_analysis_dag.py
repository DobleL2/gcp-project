"""
DAG de Airflow para orquestar el análisis de sentimiento.
Monitorea el pipeline y genera reportes de alertas.
"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.providers.google.cloud.operators.bigquery import BigQueryExecuteQueryOperator
from airflow.providers.google.cloud.hooks.bigquery import BigQueryHook
from datetime import datetime, timedelta
import os

# Configuración
PROJECT_ID = os.getenv("PROJECT_ID", "tu-proyecto-gcp")
DATASET_NAME = os.getenv("DATASET_NAME", "sentiment_analysis")
TABLE_NAME = os.getenv("TABLE_NAME", "reviews")

default_args = {
    'owner': 'data-engineering',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'sentiment_analysis_pipeline',
    default_args=default_args,
    description='Orquesta el pipeline completo de análisis de sentimiento',
    schedule_interval=timedelta(minutes=10),
    catchup=False,
    tags=['sentiment', 'gcp', 'ml'],
)

def check_pipeline_health(**context):
    """Verifica que el pipeline esté procesando datos."""
    hook = BigQueryHook()
    
    query = f"""
    SELECT 
        COUNT(*) as total_reviews,
        COUNT(DISTINCT DATE(timestamp)) as days_with_data,
        MAX(processed_at) as last_processed
    FROM `{PROJECT_ID}.{DATASET_NAME}.{TABLE_NAME}`
    WHERE processed_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
    """
    
    result = hook.get_first(query)
    
    if result[0] == 0:
        raise ValueError("⚠️ No se han procesado reseñas en la última hora")
    
    print(f"✅ Pipeline saludable: {result[0]} reseñas procesadas")
    return result

def generate_negative_reviews_alert(**context):
    """Genera alerta si hay muchas reseñas negativas."""
    hook = BigQueryHook()
    
    query = f"""
    SELECT 
        COUNT(*) as negative_count,
        STRING_AGG(review_text, ' | ' LIMIT 5) as sample_reviews
    FROM `{PROJECT_ID}.{DATASET_NAME}.{TABLE_NAME}`
    WHERE sentiment_label = 'NEGATIVE'
      AND processed_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
    """
    
    result = hook.get_first(query)
    negative_count = result[0]
    
    if negative_count > 10:
        alert_message = f"""
        🚨 ALERTA: {negative_count} reseñas negativas en la última hora
        
        Muestra de reseñas:
        {result[1]}
        """
        print(alert_message)
        # Aquí podrías enviar un email o notificación
    else:
        print(f"✅ Nivel normal de reseñas negativas: {negative_count}")
    
    return negative_count

# Tareas del DAG
check_health = PythonOperator(
    task_id='check_pipeline_health',
    python_callable=check_pipeline_health,
    dag=dag,
)

generate_report = BigQueryExecuteQueryOperator(
    task_id='generate_sentiment_report',
    sql=f"""
    SELECT 
        sentiment_label,
        COUNT(*) as count,
        AVG(sentiment_score) as avg_score,
        TIMESTAMP_TRUNC(processed_at, HOUR) as hour
    FROM `{PROJECT_ID}.{DATASET_NAME}.{TABLE_NAME}`
    WHERE processed_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
    GROUP BY sentiment_label, hour
    ORDER BY hour DESC, sentiment_label
    """,
    destination_dataset_table=f'{PROJECT_ID}.{DATASET_NAME}.sentiment_hourly_report',
    write_disposition='WRITE_TRUNCATE',
    dag=dag,
)

check_negative_reviews = PythonOperator(
    task_id='check_negative_reviews',
    python_callable=generate_negative_reviews_alert,
    dag=dag,
)

# Dependencias
check_health >> generate_report >> check_negative_reviews

