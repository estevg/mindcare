-- =====================================================================
-- MindCare · Tu entrenador emocional diario
-- Script de creación de la base de datos del proyecto
-- GA6-220501096-AA2-EV02 (estructura y restricciones) y AA2-EV03 (script)
-- Aprendiz: Esteban David Vega Iriarte · Ficha 3235908
-- Motor: MySQL 8 (InnoDB, utf8mb4) · Modelo: 6 tablas, 3FN (GA6-AA1-EV01)
-- =====================================================================

-- PASO 1: CREAR LA BASE DE DATOS
-- Se borra si existe para que el script se pueda ejecutar varias veces sin errores.
DROP DATABASE IF EXISTS mindcare;
CREATE DATABASE mindcare CHARACTER SET utf8mb4 COLLATE utf8mb4_spanish_ci;
USE mindcare;

-- PASO 2: TABLA USUARIO
-- Persona que usa la app. Correo y cédula no se pueden repetir.
CREATE TABLE usuario (
    id_usuario        INT AUTO_INCREMENT PRIMARY KEY,
    nombres           VARCHAR(60)  NOT NULL,
    apellidos         VARCHAR(60)  NOT NULL,
    cedula            VARCHAR(15)  NOT NULL UNIQUE,
    fecha_nacimiento  DATE         NOT NULL,
    correo            VARCHAR(120) NOT NULL UNIQUE,
    contrasena        VARCHAR(255) NOT NULL,          -- se guarda el hash, nunca el texto plano
    fecha_registro    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_usuario_cedula CHECK (cedula REGEXP '^[0-9]{6,15}$'),
    CONSTRAINT chk_usuario_correo CHECK (correo LIKE '%_@_%._%')
) ENGINE = InnoDB;

-- PASO 3: TABLA EVALUACION
-- Autoevaluación diaria de ánimo, ansiedad y estrés en escala de 0 a 10.
CREATE TABLE evaluacion (
    id_evaluacion  INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario     INT     NOT NULL,
    fecha          DATE    NOT NULL,
    animo          TINYINT NOT NULL,
    ansiedad       TINYINT NOT NULL,
    estres         TINYINT NOT NULL,
    nota           TEXT    NULL,
    CONSTRAINT chk_eval_animo    CHECK (animo    BETWEEN 0 AND 10),
    CONSTRAINT chk_eval_ansiedad CHECK (ansiedad BETWEEN 0 AND 10),
    CONSTRAINT chk_eval_estres   CHECK (estres   BETWEEN 0 AND 10),
    CONSTRAINT uq_eval_usuario_fecha UNIQUE (id_usuario, fecha),   -- una evaluación por día
    CONSTRAINT fk_eval_usuario FOREIGN KEY (id_usuario)
        REFERENCES usuario (id_usuario) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE = InnoDB;

-- PASO 4: TABLA ACTIVIDAD
-- Catálogo de ejercicios de bienestar (respiración, mindfulness, journaling).
CREATE TABLE actividad (
    id_actividad  INT AUTO_INCREMENT PRIMARY KEY,
    titulo        VARCHAR(80)  NOT NULL UNIQUE,
    categoria     VARCHAR(20)  NOT NULL,
    duracion      SMALLINT     NOT NULL,              -- minutos
    descripcion   TEXT         NOT NULL,
    CONSTRAINT chk_act_categoria CHECK (categoria IN ('Respiración', 'Mindfulness', 'Journaling')),
    CONSTRAINT chk_act_duracion  CHECK (duracion BETWEEN 1 AND 60)
) ENGINE = InnoDB;

-- PASO 5: TABLA ACTIVIDAD_REALIZADA
-- Tabla intermedia que resuelve la relación N:M entre usuario y actividad.
CREATE TABLE actividad_realizada (
    id_realizada  INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario    INT  NOT NULL,
    id_actividad  INT  NOT NULL,
    fecha         DATE NOT NULL,
    CONSTRAINT fk_real_usuario FOREIGN KEY (id_usuario)
        REFERENCES usuario (id_usuario) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_real_actividad FOREIGN KEY (id_actividad)
        REFERENCES actividad (id_actividad) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE = InnoDB;

-- PASO 6: TABLA ENTRADA_DIARIO
-- Diario emocional: la emoción del día y lo que la persona quiere escribir.
CREATE TABLE entrada_diario (
    id_entrada  INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario  INT         NOT NULL,
    fecha       DATE        NOT NULL,
    emocion     VARCHAR(10) NOT NULL,
    texto       TEXT        NOT NULL,
    CONSTRAINT chk_diario_emocion CHECK (emocion IN ('Feliz', 'Tranquila', 'Neutral', 'Ansiosa', 'Triste')),
    CONSTRAINT fk_diario_usuario FOREIGN KEY (id_usuario)
        REFERENCES usuario (id_usuario) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE = InnoDB;

-- PASO 7: TABLA RECOMENDACION
-- Actividad sugerida a un usuario, con el motivo (por ejemplo, ansiedad alta ayer).
CREATE TABLE recomendacion (
    id_recomendacion  INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario        INT          NOT NULL,
    id_actividad      INT          NOT NULL,
    fecha             DATE         NOT NULL,
    motivo            VARCHAR(200) NOT NULL,
    CONSTRAINT fk_reco_usuario FOREIGN KEY (id_usuario)
        REFERENCES usuario (id_usuario) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_reco_actividad FOREIGN KEY (id_actividad)
        REFERENCES actividad (id_actividad) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE = InnoDB;

-- PASO 8: ÍNDICES PARA LAS CONSULTAS MÁS FRECUENTES (historial por usuario y fecha)
CREATE INDEX idx_eval_usuario_fecha   ON evaluacion (id_usuario, fecha);
CREATE INDEX idx_diario_usuario_fecha ON entrada_diario (id_usuario, fecha);
CREATE INDEX idx_real_usuario_fecha   ON actividad_realizada (id_usuario, fecha);

-- PASO 9: DATOS DE EJEMPLO
-- Las 6 actividades de la maqueta de MindCare (actividades.html).
INSERT INTO actividad (titulo, categoria, duracion, descripcion) VALUES
    ('Respiración 4-7-8',     'Respiración', 5,  'Inhala 4 segundos, sostén 7 y exhala 8. Repite cuatro ciclos.'),
    ('Escaneo corporal',      'Mindfulness', 10, 'Recorre el cuerpo de los pies a la cabeza notando cada sensación.'),
    ('Tres cosas buenas',     'Journaling',  5,  'Escribe tres cosas buenas del día y por qué pasaron.'),
    ('Respiración en caja',   'Respiración', 10, 'Inhala, sostén, exhala y sostén, cada paso en 4 segundos.'),
    ('Atención al presente',  'Mindfulness', 15, 'Observa sonidos, olores y sensaciones del momento sin juzgarlos.'),
    ('Carta a mí mismo',      'Journaling',  15, 'Escribe una carta amable a ti mismo sobre lo que estás viviendo.');

-- Usuarios de prueba (datos ficticios; la contraseña va como hash bcrypt de ejemplo).
INSERT INTO usuario (nombres, apellidos, cedula, fecha_nacimiento, correo, contrasena) VALUES
    ('Laura',  'Gómez Díaz',    '1045678123', '2001-03-14', 'laura.gomez@correo.com',  '$2y$10$abcdefghijklmnopqrstuuJ2Tq8Yb1xVQ6eS0nYcP1R9dQ3mW5a'),
    ('Andrés', 'Pérez Molina',  '1002345987', '1998-09-02', 'andres.perez@correo.com', '$2y$10$abcdefghijklmnopqrstuuK7Lm2Pq4Rs6Tu8Vw0Xy2Za4Bc6De8F'),
    ('Camila', 'Rojas Herrera', '1143987654', '2004-12-20', 'camila.rojas@correo.com', '$2y$10$abcdefghijklmnopqrstuuM1No3Pq5Rs7Tu9Vw1Xy3Za5Bc7De9G');

INSERT INTO evaluacion (id_usuario, fecha, animo, ansiedad, estres, nota) VALUES
    (1, '2026-12-10', 7, 3, 4, 'Buen día, dormí bien.'),
    (1, '2026-12-11', 5, 7, 6, 'Semana de entregas.'),
    (2, '2026-12-11', 8, 2, 3, NULL),
    (3, '2026-12-12', 4, 8, 7, 'Me sentí con mucha presión.');

INSERT INTO entrada_diario (id_usuario, fecha, emocion, texto) VALUES
    (1, '2026-12-10', 'Tranquila', 'Salí a caminar en la tarde y me sentí en calma.'),
    (1, '2026-12-11', 'Ansiosa',   'Tengo varias entregas y no sé por dónde empezar.'),
    (3, '2026-12-12', 'Triste',    'No me fue bien en el examen.');

INSERT INTO actividad_realizada (id_usuario, id_actividad, fecha) VALUES
    (1, 1, '2026-12-11'),
    (1, 3, '2026-12-11'),
    (3, 2, '2026-12-12');

INSERT INTO recomendacion (id_usuario, id_actividad, fecha, motivo) VALUES
    (1, 4, '2026-12-12', 'Tu nivel de ansiedad estuvo alto ayer; prueba una respiración en caja.'),
    (3, 6, '2026-12-13', 'Ayer registraste tristeza; escribir una carta amable puede ayudarte.');

-- PASO 10: VERIFICAR
SHOW TABLES;
SELECT u.nombres, e.fecha, e.animo, e.ansiedad, e.estres
FROM evaluacion e JOIN usuario u ON u.id_usuario = e.id_usuario
ORDER BY e.fecha;
