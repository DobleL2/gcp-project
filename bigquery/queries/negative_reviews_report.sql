-- Reporte de reseñas negativas para alertas

SELECT
  user_id,
  review_text,
  sentiment_score,
  timestamp,
  processed_at
FROM `sentiment_analysis.reviews`
WHERE sentiment_label = 'NEGATIVE'
  AND processed_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
ORDER BY sentiment_score ASC, timestamp DESC
LIMIT 50;

