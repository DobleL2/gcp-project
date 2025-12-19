# Sistema Inteligente de Análisis de Sentimiento (GCP End-to-End)

## Arquitectura

```
Generación → Pub/Sub → Cloud Storage → Dataflow → BigQuery → Vertex AI
                                                              ↓
                                                          Airflow (Orquestación)
```

## Prerequisitos

- Cuenta de Google Cloud Platform activa
- `gcloud` CLI instalado y configurado
- Python 3.9+
- Proyecto GCP con billing habilitado

## Configuración Inicial

1. **Configurar variables de entorno:**
```bash
export PROJECT_ID="tu-proyecto-gcp"
export REGION="us-central1"
export BUCKET_NAME="sentiment-analysis-data-lake"
export TOPIC_NAME="reviews-topic"
export SUBSCRIPTION_NAME="reviews-subscription"
export DATASET_NAME="sentiment_analysis"
export TABLE_NAME="reviews"
```

2. **Ejecutar script de setup:**
```bash
chmod +x setup/setup_gcp_resources.sh
./setup/setup_gcp_resources.sh
```

3. **Crear esquema de BigQuery:**
```bash
bq mk --dataset ${PROJECT_ID}:${DATASET_NAME}
bq query --use_legacy_sql=false < setup/create_bigquery_schema.sql
```

## Componentes

### 1. Generador de Datos
Simula envío de reseñas a Pub/Sub.

```bash
cd data_generator
pip install -r requirements.txt
python generate_reviews.py
```

### 2. Pipeline Dataflow
Procesa y limpia datos en tiempo real.

```bash
cd dataflow
pip install -r requirements.txt
./../scripts/deploy_dataflow.sh
```

### 3. Airflow DAGs
Orquesta el flujo completo.

```bash
cd airflow
pip install -r requirements.txt
# Copiar DAGs a directorio de Airflow
cp dags/*.py /path/to/airflow/dags/
```

## Flujo de Datos

1. **Generación**: `generate_reviews.py` envía JSONs a Pub/Sub
2. **Captura**: Pub/Sub guarda en Cloud Storage (backup automático)
3. **Limpieza**: Dataflow procesa y normaliza
4. **Análisis**: BigQuery almacena y clasifica sentimiento
5. **Acción**: Airflow monitorea y genera alertas

## Costos Estimados

- **2 días de prueba**: $5-9 USD
- **Servicios serverless**: $0 (dentro de capas gratuitas)
- **Compute Engine**: ~$0.50/día (e2-medium)
- **Dataflow**: ~$2-4/día (workers temporales)

## Troubleshooting

### Error: Topic no encontrado
Ejecuta `setup/setup_gcp_resources.sh` para crear los recursos necesarios.

### Error: Permisos insuficientes
Asegúrate de tener los siguientes roles IAM:
- Pub/Sub Editor
- Storage Admin
- Dataflow Worker
- BigQuery Data Editor
- Service Account User

### Pipeline de Dataflow no procesa datos
Verifica que:
1. El generador esté enviando datos a Pub/Sub
2. La subscription esté activa
3. Los workers de Dataflow tengan permisos suficientes

