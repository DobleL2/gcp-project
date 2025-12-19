-- Crear tabla de reseñas en BigQuery
CREATE TABLE IF NOT EXISTS `sentiment_analysis.reviews` (
  message_id STRING,
  user_id STRING,
  review_text STRING,
  timestamp TIMESTAMP,
  processed_at TIMESTAMP,
  sentiment_label STRING,
  sentiment_score FLOAT64,
  cleaned_review STRING
)
PARTITION BY DATE(timestamp)
CLUSTER BY sentiment_label;

