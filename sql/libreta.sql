-- =====================================================================
-- GA6-220501096-AA2-EV01
-- Destrezas y conocimientos en el manejo de sentencias DDL y DML de SQL
-- Taller: tabla "libreta"
-- Aprendiz: Esteban David Vega Iriarte · Ficha 3235908
-- Motor: MySQL 8 · Herramienta: MySQL Workbench
-- =====================================================================

-- Base de datos de trabajo para el taller.
CREATE DATABASE IF NOT EXISTS taller_libreta;
USE taller_libreta;

-- Si se vuelve a ejecutar el script, empieza de cero.
DROP TABLE IF EXISTS libreta;

-- 1. Crear la tabla "libreta" con nombre (20), domicilio (30) y teléfono (11).
CREATE TABLE libreta (
    nombre    VARCHAR(20),
    domicilio VARCHAR(30),
    telefono  VARCHAR(11)
);

-- 2. Ver las tablas existentes para comprobar que se creó "libreta".
SHOW TABLES;

-- 3. Ver la estructura de la tabla "libreta".
DESCRIBE libreta;

-- 4. Ingresar los dos registros del enunciado.
INSERT INTO libreta (nombre, domicilio, telefono) VALUES ('Alberto Mores', 'Colon 123', '4234567');
INSERT INTO libreta (nombre, domicilio, telefono) VALUES ('Juan Torres', 'Avellaneda 135', '4458787');

-- 5. Seleccionar y mostrar todos los registros.
SELECT * FROM libreta;

-- 6. Actualizar los datos que se acaban de insertar.
--    Alberto Mores se mudó y cambió de teléfono; Juan Torres cambió de teléfono.
UPDATE libreta SET domicilio = 'Colon 456', telefono = '4234999' WHERE nombre = 'Alberto Mores';
UPDATE libreta SET telefono = '4458000' WHERE nombre = 'Juan Torres';
SELECT * FROM libreta;

-- 7. Insertar cinco registros más (una sola sentencia con varias filas).
INSERT INTO libreta (nombre, domicilio, telefono) VALUES
    ('Maria Lopez',   'Calle 72 45-10',   '3014567890'),
    ('Carlos Rueda',  'Carrera 43 80-25', '3157894561'),
    ('Ana Martinez',  'Calle 84 52-30',   '3209876543'),
    ('Luis Herrera',  'Carrera 54 68-12', '3001234567'),
    ('Sofia Castro',  'Calle 98 46-70',   '3112345678');
SELECT * FROM libreta;

-- 8. Contar cuántos registros hay en la tabla (2 iniciales + 5 nuevos = 7).
SELECT COUNT(*) AS total_registros FROM libreta;
