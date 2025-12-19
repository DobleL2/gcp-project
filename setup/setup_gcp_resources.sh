#!/bin/bash

# Script para configurar recursos de GCP
# Uso: ./setup/setup_gcp_resources.sh

PROJECT_ID=${PROJECT_ID:-"gcp-end-to-end-481621"}
REGION=${REGION:-"us-central1"}
BUCKET_NAME=${BUCKET_NAME:-"sentiment-analysis-data-lake"}
TOPIC_NAME=${TOPIC_NAME:-"reviews-topic"}
SUBSCRIPTION_NAME=${SUBSCRIPTION_NAME:-"reviews-subscription"}
DATASET_NAME=${DATASET_NAME:-"sentiment_analysis"}

echo "🚀 Configurando proyecto GCP: $PROJECT_ID"

# Configurar proyecto
gcloud config set project $PROJECT_ID

# Habilitar APIs necesarias (sin facturación requerida)
echo "📦 Habilitando APIs (sin facturación requerida)..."
gcloud services enable pubsub.googleapis.com || echo "⚠️ Pub/Sub API ya habilitada o error"
gcloud services enable storage.googleapis.com || echo "⚠️ Storage API ya habilitada o error"
gcloud services enable bigquery.googleapis.com || echo "⚠️ BigQuery API ya habilitada o error"

# Habilitar APIs que requieren facturación
echo "📦 Habilitando APIs (requieren facturación)..."
gcloud services enable dataflow.googleapis.com || echo "⚠️ Dataflow API requiere facturación habilitada"
gcloud services enable aiplatform.googleapis.com || echo "⚠️ Vertex AI API requiere facturación habilitada"
gcloud services enable compute.googleapis.com || echo "⚠️ Compute Engine API requiere facturación habilitada"

# Crear bucket de Cloud Storage
echo "🪣 Creando bucket: $BUCKET_NAME"
gsutil mb -p $PROJECT_ID -c STANDARD -l $REGION gs://$BUCKET_NAME/ || echo "Bucket ya existe"

# Crear topic de Pub/Sub
echo "📢 Creando topic: $TOPIC_NAME"
gcloud pubsub topics create $TOPIC_NAME || echo "Topic ya existe"

# Crear subscription de Pub/Sub
echo "📬 Creando subscription: $SUBSCRIPTION_NAME"
gcloud pubsub subscriptions create $SUBSCRIPTION_NAME \
    --topic=$TOPIC_NAME \
    --ack-deadline=60 || echo "Subscription ya existe"

# Crear dataset de BigQuery
echo "📊 Creando dataset: $DATASET_NAME"
bq mk --dataset --location=$REGION ${PROJECT_ID}:${DATASET_NAME} || echo "Dataset ya existe"

echo "✅ Configuración completada!"
echo ""
echo "Variables de entorno configuradas:"
echo "PROJECT_ID=$PROJECT_ID"
echo "REGION=$REGION"
echo "BUCKET_NAME=$BUCKET_NAME"
echo "TOPIC_NAME=$TOPIC_NAME"
echo "SUBSCRIPTION_NAME=$SUBSCRIPTION_NAME"
echo "DATASET_NAME=$DATASET_NAME"

