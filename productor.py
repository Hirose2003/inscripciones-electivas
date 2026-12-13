import pika
import json
import uuid

# Configuración de conexión con RabbitMQ
conexion = pika.BlockingConnection(
    pika.ConnectionParameters(
        host="localhost",
        port=5672,
        credentials=pika.PlainCredentials("admin", "admin123")
    )
)

canal = conexion.channel()

# Declarar la cola
canal.queue_declare(
    queue="solicitudes_inscripcion",
    durable=True
)

# Crear solicitud de inscripción
solicitud = {
    "id_solicitud": str(uuid.uuid4()),
    "curso_id": 1,
"codigo_estudiante": "EST001"
}

# Enviar mensaje
canal.basic_publish(
    exchange="",
    routing_key="solicitudes_inscripcion",
    body=json.dumps(solicitud),
    properties=pika.BasicProperties(
        delivery_mode=2,
        content_type="application/json"
    )
)

print("Solicitud enviada correctamente:")
print(json.dumps(solicitud, indent=4))

conexion.close()
