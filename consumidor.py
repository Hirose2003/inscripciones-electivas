
import pika
import json
import psycopg2

# Conexion a PostgreSQL
conexion = psycopg2.connect(
    host="localhost",
    database="electivas",
    user="admin",
    password="admin123",
    port="5432"
)

# Conexion a RabbitMQ
credenciales = pika.PlainCredentials("admin", "admin123")

parametros = pika.ConnectionParameters(
    host="localhost",
    port=5672,
    credentials=credenciales
)

conexion_rabbit = pika.BlockingConnection(parametros)
canal = conexion_rabbit.channel()

# Declarar la cola
canal.queue_declare(
    queue="solicitudes_inscripcion",
    durable=True
)

def procesar_mensaje(ch, method, properties, body):
    try:
        solicitud = json.loads(body)

        id_solicitud = solicitud["id_solicitud"]
        curso_id = solicitud["curso_id"]
        codigo_estudiante = solicitud["codigo_estudiante"]

        cursor = conexion.cursor()

        # Registrar la inscripcion evitando duplicados
        cursor.execute("""
            INSERT INTO inscripciones
                (id, curso_id, codigo_estudiante)
            VALUES (%s, %s, %s)
            ON CONFLICT (curso_id, codigo_estudiante)
            DO NOTHING
            RETURNING id;
        """, (id_solicitud, curso_id, codigo_estudiante))

        resultado = cursor.fetchone()

        if resultado is None:
            conexion.commit()
            print("La inscripcion ya existe.")
            ch.basic_ack(delivery_tag=method.delivery_tag)
            cursor.close()
            return

        # Descontar un cupo disponible
        cursor.execute("""
            UPDATE cursos
            SET cupos_disponibles = cupos_disponibles - 1
            WHERE id = %s AND cupos_disponibles > 0
            RETURNING id;
        """, (curso_id,))

        if cursor.fetchone() is None:
            conexion.rollback()
            print("No hay cupos disponibles para este curso.")
            ch.basic_ack(delivery_tag=method.delivery_tag)
            cursor.close()
            return

        conexion.commit()

        print("Inscripcion registrada correctamente:")
        print(json.dumps(solicitud, indent=4))

        ch.basic_ack(delivery_tag=method.delivery_tag)
        cursor.close()

    except Exception as error:
        conexion.rollback()
        print("Error al procesar la solicitud:", error)
        ch.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=True
        )

# Consumir mensajes
canal.basic_qos(prefetch_count=1)

canal.basic_consume(
    queue="solicitudes_inscripcion",
    on_message_callback=procesar_mensaje,
    auto_ack=False
)

print("Esperando solicitudes de inscripcion...")

canal.start_consuming()
