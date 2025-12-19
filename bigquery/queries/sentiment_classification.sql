-- Clasificación de sentimiento usando BigQuery ML
-- Crea un modelo de ML para clasificar sentimientos

CREATE OR REPLACE MODEL `sentiment_analysis.sentiment_classifier`
OPTIONS(
  model_type='logistic_reg',
  input_label_cols=['sentiment_label']
) AS
SELECT
  cleaned_review,
  sentiment_label,
  sentiment_score
FROM `sentiment_analysis.reviews`
WHERE sentiment_label IS NOT NULL
  AND cleaned_review IS NOT NULL
LIMIT 10000;

