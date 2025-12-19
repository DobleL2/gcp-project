# Proyecto: Sistema Inteligente de Análisis de Sentimiento (GCP End-to-End)

## 1. Visión General
Este proyecto implementa una Plataforma Moderna de Datos e IA basada en Google Cloud Platform. El objetivo es transformar datos crudos de reseñas de clientes en "valor de negocio" mediante una arquitectura integrada, cohesiva y mayoritariamente serverless.

## 2. Arquitectura de Ingesta y Datos (Panorama Completo)



1.  **Generación de Datos (Origen):** Script de Python hospedado en Compute Engine que simula el tráfico de una app enviando JSONs.
2.  **Ingesta (Pub/Sub):** Recepción de mensajes en tiempo real, permitiendo un desacoplamiento total entre el origen y el backend.
3.  **Almacenamiento (Cloud Storage):** Data Lake unificado para guardar el histórico de mensajes crudos con durabilidad masiva.
4.  **Procesamiento (Dataflow):** Pipeline en Apache Beam para limpiar y normalizar los datos en tiempo real.
5.  **Almacén de Datos (BigQuery):** Cerebro analítico (OLAP) donde reside el modelo de datos listo para consulta y entrenamiento de IA.
6.  **IA y MLOps (Vertex AI):** Plataforma para desplegar el modelo de análisis de sentimiento avanzado.
7.  **Orquestación (Airflow en VM):** Coordinación de los flujos de trabajo (DAGs) para mover el dato entre etapas.

## 3. Desglose de Herramientas y Casos de Uso

| Herramienta | Rol Crítico | Solución de Bajo Costo |
| :--- | :--- | :--- |
| **Python Script** | Generador de origen | Ejecutado localmente en la VM ($0). |
| **Pub/Sub** | Ingesta asíncrona | Capa gratuita hasta 10GB mensuales ($0). |
| **Cloud Storage** | Cimiento del Data Lake | Almacenamiento Standard (centavos por GB). |
| **Dataflow** | Motor de transformación | Workers temporales (pago por uso por hora). |
| **BigQuery** | Almacén analítico | Capa gratuita de 1TB de consultas/mes ($0). |
| **Vertex AI** | Ecosistema MLOps | BigQuery ML como alternativa gratuita/barata. |
| **Compute Engine** | Host de Orquestación | Instancia e2-medium gestionada manualmente. |

## 4. El "Camino del Dato" (Workflow)
1.  **Generación:** El script envía `{'user': '123', 'review': 'Excelente producto'}` a Pub/Sub.
2.  **Captura:** El mensaje se guarda en Cloud Storage como respaldo.
3.  **Limpieza:** Dataflow extrae el mensaje de Pub/Sub y lo limpia.
4.  **Análisis:** Los datos llegan a BigQuery donde una consulta SQL clasifica el sentimiento.
5.  **Acción:** Airflow monitorea que el flujo termine y envía un reporte de alertas si hay sentimientos negativos.

## 5. Estimación de Costos Final (2 días)
* **Servicios Serverless:** $0.00 USD (Dentro de capas gratuitas).
* **Cómputo (VM + Dataflow):** ~$5.00 - $9.00 USD total por el periodo de prueba.