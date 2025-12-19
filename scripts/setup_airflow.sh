#!/bin/bash

# Script para configurar Airflow en Compute Engine
# Ejecutar en la VM de Compute Engine

set -e

echo "🚀 Configurando Airflow..."

# Instalar dependencias
pip install apache-airflow==2.7.0
pip install apache-airflow-providers-google==10.4.0

# Inicializar Airflow
export AIRFLOW_HOME=~/airflow
airflow db init

# Crear usuario admin
airflow users create \
    --username admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com \
    --password admin

# Copiar DAGs
mkdir -p $AIRFLOW_HOME/dags
cp airflow/dags/*.py $AIRFLOW_HOME/dags/

echo "✅ Airflow configurado!"
echo "Iniciar con: airflow webserver --port 8080 & airflow scheduler"

