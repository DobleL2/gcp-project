# Guía de Inicio Rápido

## Pasos para poner en marcha el sistema

### 1. Configuración Inicial (5 minutos)

```bash
# Configurar variables de entorno
export PROJECT_ID="gcp-end-to-end-481621"
export REGION="us-central1"
export BUCKET_NAME="sentiment-analysis-data-lake"
export TOPIC_NAME="reviews-topic"
export SUBSCRIPTION_NAME="reviews-subscription"
export DATASET_NAME="sentiment_analysis"
export TABLE_NAME="reviews"

# O usar el archivo .env
cp .env.example .env
# Editar .env con tus valores
source .env
```

### 2. Crear Recursos de GCP (2 minutos)

```bash
# Ejecutar script de setup
./setup/setup_gcp_resources.sh
```

Este script:
- ✅ Habilita las APIs necesarias
- ✅ Crea el bucket de Cloud Storage
- ✅ Crea el topic y subscription de Pub/Sub
- ✅ Crea el dataset de BigQuery

### 3. Crear Esquema de BigQuery (1 minuto)

```bash
# Crear tabla en BigQuery
bq query --use_legacy_sql=false < setup/create_bigquery_schema.sql
```

### 4. Desplegar Pipeline de Dataflow (3 minutos)

```bash
# Instalar dependencias
cd dataflow
pip install -r requirements.txt

# Desplegar pipeline
cd ..
./scripts/deploy_dataflow.sh
```

### 5. Iniciar Generador de Datos (opcional, para pruebas)

```bash
# En otra terminal
cd data_generator
pip install -r requirements.txt
python generate_reviews.py
```

### 6. Configurar Airflow (en Compute Engine)

```bash
# En la VM de Compute Engine
./scripts/setup_airflow.sh

# Iniciar Airflow
airflow webserver --port 8080 &
airflow scheduler
```

## Verificación

### Verificar que los datos fluyen:

1. **Pub/Sub**: Ver mensajes en la consola de GCP
2. **Dataflow**: Ver job ejecutándose en la consola
3. **BigQuery**: Ejecutar query:
```sql
SELECT * FROM `sentiment_analysis.reviews` 
ORDER BY processed_at DESC 
LIMIT 10;
```

### Monitorear costos:

```bash
# Ver uso de recursos
gcloud billing accounts list
```

## Orden de Ejecución Recomendado

1. ✅ Setup de recursos GCP
2. ✅ Desplegar Dataflow
3. ✅ Iniciar generador de datos
4. ✅ Verificar datos en BigQuery
5. ✅ Configurar Airflow (opcional)

## Troubleshooting

### Error: "Topic no encontrado"
```bash
# Verificar que el topic existe
gcloud pubsub topics list
```

### Error: "Permisos insuficientes"
```bash
# Verificar roles IAM
gcloud projects get-iam-policy $PROJECT_ID
```

### Pipeline de Dataflow no procesa
```bash
# Ver logs del job
gcloud dataflow jobs list --region=$REGION
```

