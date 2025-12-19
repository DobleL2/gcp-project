"""
Transformaciones personalizadas para el pipeline de Dataflow.
"""

import apache_beam as beam
import re
from datetime import datetime

class CleanReview(beam.DoFn):
    """Limpia y normaliza el texto de la reseña."""
    
    def process(self, element):
        review_text = element.get('review', '')
        
        # Limpiar texto
        cleaned = review_text.strip()
        cleaned = re.sub(r'\s+', ' ', cleaned)  # Múltiples espacios
        cleaned = cleaned.lower()  # Minúsculas
        
        element['cleaned_review'] = cleaned
        yield element

class ExtractTimestamp(beam.DoFn):
    """Extrae y parsea el timestamp del mensaje."""
    
    def process(self, element):
        timestamp_str = element.get('timestamp', '')
        
        try:
            # Parsear ISO format
            timestamp_parsed = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        except:
            timestamp_parsed = datetime.utcnow()
        
        element['timestamp_parsed'] = timestamp_parsed
        yield element

class ClassifySentiment(beam.DoFn):
    """Clasifica el sentimiento usando reglas simples (puede reemplazarse con ML)."""
    
    # Palabras clave para clasificación
    POSITIVE_WORDS = ['excelente', 'increíble', 'recomendado', 'mejor', 'satisfecho', 
                      'perfecto', 'calidad', 'bueno', 'genial', 'fantástico']
    NEGATIVE_WORDS = ['decepcionado', 'pobre', 'defectuoso', 'mala', 'rompió', 
                      'insatisfecho', 'malo', 'terrible', 'horrible', 'no funciona']
    
    def process(self, element):
        cleaned_review = element.get('cleaned_review', '')
        
        # Contar palabras positivas y negativas
        positive_count = sum(1 for word in self.POSITIVE_WORDS if word in cleaned_review)
        negative_count = sum(1 for word in self.NEGATIVE_WORDS if word in cleaned_review)
        
        # Clasificar sentimiento
        if positive_count > negative_count:
            sentiment_label = 'POSITIVE'
            sentiment_score = min(0.5 + (positive_count * 0.1), 1.0)
        elif negative_count > positive_count:
            sentiment_label = 'NEGATIVE'
            sentiment_score = max(0.0, 0.5 - (negative_count * 0.1))
        else:
            sentiment_label = 'NEUTRAL'
            sentiment_score = 0.5
        
        element['sentiment_label'] = sentiment_label
        element['sentiment_score'] = sentiment_score
        
        yield element

