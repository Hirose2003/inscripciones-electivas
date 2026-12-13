CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE cursos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    cupos_disponibles INTEGER NOT NULL CHECK (cupos_disponibles >= 0)
);

CREATE TABLE inscripciones (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    curso_id INTEGER NOT NULL REFERENCES cursos(id),
    codigo_estudiante VARCHAR(30) NOT NULL,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_inscripcion UNIQUE (curso_id, codigo_estudiante)
);

INSERT INTO cursos (nombre, descripcion, cupos_disponibles)
VALUES
('Programacion Web', 'Desarrollo de aplicaciones web', 20),
('Bases de Datos', 'Administracion de bases de datos', 15),
('Inteligencia Artificial', 'Fundamentos de inteligencia artificial', 0);
