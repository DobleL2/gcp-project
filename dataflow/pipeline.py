"""
Pipeline de Apache Beam para procesar reseñas desde Pub/Sub.
Limpia, normaliza y carga datos a BigQuery.
"""

import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions, GoogleCloudOptions
from apache_beam.io import ReadFromPubSub
from apache_beam.io import WriteToBigQuery
from transforms import CleanReview, ExtractTimestamp, ClassifySentiment
import json
import os

# Configuración
PROJECT_ID = os.getenv("PROJECT_ID", "tu-proyecto-gcp")
SUBSCRIPTION_NAME = os.getenv("SUBSCRIPTION_NAME", "reviews-subscription")
DATASET_NAME = os.getenv("DATASET_NAME", "sentiment_analysis")
TABLE_NAME = os.getenv("TABLE_NAME", "reviews")
REGION = os.getenv("REGION", "us-central1")

def run_pipeline(argv=None):
    """Ejecuta el pipeline de Dataflow."""
    import sys
    
    # Parsear argumentos de línea de comandos
    if argv is None:
        argv = sys.argv
    
    # Opciones del pipeline (acepta argumentos de línea de comandos)
    pipeline_options = PipelineOptions(argv)
    
    # Obtener valores de argumentos o variables de entorno
    gcloud_options = pipeline_options.view_as(GoogleCloudOptions)
    project = gcloud_options.project or PROJECT_ID
    region = gcloud_options.region or REGION
    
    subscription_path = f"projects/{project}/subscriptions/{SUBSCRIPTION_NAME}"
    table_spec = f"{project}:{DATASET_NAME}.{TABLE_NAME}"
    
    with beam.Pipeline(options=pipeline_options) as pipeline:
        (
            pipeline
            | "Read from Pub/Sub" >> ReadFromPubSub(subscription=subscription_path)
            | "Parse JSON" >> beam.Map(lambda x: json.loads(x.decode('utf-8')))
            | "Add Message ID" >> beam.Map(lambda x: {
                **x,
                'message_id': str(hash(str(x)))
            })
            | "Clean Review" >> beam.ParDo(CleanReview())
            | "Extract Timestamp" >> beam.ParDo(ExtractTimestamp())
            | "Classify Sentiment" >> beam.ParDo(ClassifySentiment())
            | "Format for BigQuery" >> beam.Map(format_for_bigquery)
            | "Write to BigQuery" >> WriteToBigQuery(
                table=table_spec,
                schema=get_bigquery_schema(),
                write_disposition=beam.io.BigQueryDisposition.WRITE_APPEND,
                create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED
            )
        )

def format_for_bigquery(element):
    """Formatea el elemento para BigQuery."""
    from datetime import datetime
    
    return {
        'message_id': element.get('message_id', ''),
        'user_id': element.get('user_id', ''),
        'review_text': element.get('review', ''),
        'timestamp': element.get('timestamp_parsed', datetime.utcnow()),
        'processed_at': datetime.utcnow(),
        'sentiment_label': element.get('sentiment_label', 'NEUTRAL'),
        'sentiment_score': element.get('sentiment_score', 0.0),
        'cleaned_review': element.get('cleaned_review', '')
    }

def get_bigquery_schema():
    """Define el esquema de BigQuery."""
    return {
        'fields': [
            {'name': 'message_id', 'type': 'STRING', 'mode': 'REQUIRED'},
            {'name': 'user_id', 'type': 'STRING', 'mode': 'NULLABLE'},
            {'name': 'review_text', 'type': 'STRING', 'mode': 'NULLABLE'},
            {'name': 'timestamp', 'type': 'TIMESTAMP', 'mode': 'NULLABLE'},
            {'name': 'processed_at', 'type': 'TIMESTAMP', 'mode': 'NULLABLE'},
            {'name': 'sentiment_label', 'type': 'STRING', 'mode': 'NULLABLE'},
            {'name': 'sentiment_score', 'type': 'FLOAT64', 'mode': 'NULLABLE'},
            {'name': 'cleaned_review', 'type': 'STRING', 'mode': 'NULLABLE'}
        ]
    }

if __name__ == "__main__":
    import sys
    run_pipeline(sys.argv)

