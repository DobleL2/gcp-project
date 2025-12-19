-- Entrenar modelo de ML avanzado usando BigQuery ML

CREATE OR REPLACE MODEL `sentiment_analysis.advanced_sentiment_model`
OPTIONS(
  model_type='BERT',
  input_label_cols=['sentiment_label'],
  max_iterations=10
) AS
SELECT
  cleaned_review AS input_text,
  sentiment_label
FROM `sentiment_analysis.reviews`
WHERE sentiment_label IN ('POSITIVE', 'NEGATIVE')
  AND cleaned_review IS NOT NULL
  AND LENGTH(cleaned_review) > 10;

