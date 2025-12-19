#!/bin/bash

# Script para desplegar el pipeline de Dataflow
# Uso: ./scripts/deploy_dataflow.sh

set -e

PROJECT_ID=${PROJECT_ID:-"gcp-end-to-end-481621"}
REGION=${REGION:-"us-central1"}
BUCKET_NAME=${BUCKET_NAME:-"sentiment-analysis-data-lake"}
SUBSCRIPTION_NAME=${SUBSCRIPTION_NAME:-"reviews-subscription"}
DATASET_NAME=${DATASET_NAME:-"sentiment_analysis"}
TABLE_NAME=${TABLE_NAME:-"reviews"}

echo "🚀 Desplegando pipeline de Dataflow..."

cd dataflow

# Instalar dependencias si no están instaladas
if ! python -c "import apache_beam" 2>/dev/null; then
    echo "📦 Instalando dependencias..."
    pip install -r requirements.txt
fi

# Configurar variables de entorno
export PROJECT_ID=$PROJECT_ID
export SUBSCRIPTION_NAME=$SUBSCRIPTION_NAME
export DATASET_NAME=$DATASET_NAME
export TABLE_NAME=$TABLE_NAME
export REGION=$REGION

python pipeline.py \
    --runner=DataflowRunner \
    --project=$PROJECT_ID \
    --region=$REGION \
    --temp_location=gs://$BUCKET_NAME/temp \
    --staging_location=gs://$BUCKET_NAME/staging \
    --streaming \
    --save_main_session \
    --setup_file=./setup.py

echo "✅ Pipeline desplegado!"

