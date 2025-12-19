"""
Generador de reseñas de clientes para simular tráfico de app.
Envía mensajes JSON a Pub/Sub en tiempo real.
"""

import json
import random
import time
from datetime import datetime
from google.cloud import pubsub_v1
import os

# Configuración
PROJECT_ID = os.getenv("PROJECT_ID", "tu-proyecto-gcp")
TOPIC_NAME = os.getenv("TOPIC_NAME", "reviews-topic")

# Reseñas de ejemplo (positivas, negativas, neutras)
SAMPLE_REVIEWS = [
    # Positivas
    "Excelente producto, muy satisfecho con la compra",
    "Increíble calidad, superó mis expectativas",
    "Muy recomendado, funciona perfectamente",
    "El mejor producto que he comprado",
    "Excelente servicio al cliente y producto de calidad",
    
    # Negativas
    "Muy decepcionado, no funciona como se esperaba",
    "Calidad muy pobre, no recomiendo",
    "Producto defectuoso, tuve que devolverlo",
    "Mala experiencia, el producto se rompió rápido",
    "No cumple con lo prometido, muy insatisfecho",
    
    # Neutras
    "El producto está bien, nada especial",
    "Cumple su función básica",
    "Es aceptable por el precio",
    "Producto regular, podría ser mejor",
    "No está mal, pero hay mejores opciones"
]

def generate_review():
    """Genera una reseña aleatoria con metadata."""
    user_id = f"user_{random.randint(1000, 9999)}"
    review_text = random.choice(SAMPLE_REVIEWS)
    timestamp = datetime.utcnow().isoformat()
    
    return {
        "user_id": user_id,
        "review": review_text,
        "timestamp": timestamp
    }

def publish_to_pubsub(publisher, topic_path, data):
    """Publica un mensaje a Pub/Sub."""
    message_data = json.dumps(data).encode("utf-8")
    
    future = publisher.publish(topic_path, message_data)
    message_id = future.result()
    
    print(f"✅ Mensaje publicado: {message_id} - {data['review'][:50]}...")
    return message_id

def main():
    """Función principal que genera y envía reseñas continuamente."""
    print(f"🚀 Iniciando generador de reseñas...")
    print(f"📢 Proyecto: {PROJECT_ID}, Topic: {TOPIC_NAME}")
    
    # Inicializar cliente de Pub/Sub
    publisher = pubsub_v1.PublisherClient()
    topic_path = publisher.topic_path(PROJECT_ID, TOPIC_NAME)
    
    # Verificar que el topic existe
    try:
        publisher.get_topic(request={"topic": topic_path})
        print(f"✅ Topic encontrado: {TOPIC_NAME}")
    except Exception as e:
        print(f"❌ Error: Topic no encontrado. Ejecuta setup_gcp_resources.sh primero")
        print(f"   Detalle: {e}")
        return
    
    # Generar reseñas cada 5-10 segundos
    interval = random.uniform(5, 10)
    count = 0
    
    try:
        while True:
            review_data = generate_review()
            publish_to_pubsub(publisher, topic_path, review_data)
            count += 1
            
            print(f"📊 Total enviado: {count} reseñas")
            time.sleep(interval)
            
    except KeyboardInterrupt:
        print(f"\n🛑 Deteniendo generador... Total enviado: {count} reseñas")

if __name__ == "__main__":
    main()

