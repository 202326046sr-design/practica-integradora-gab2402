
PRAGMA foreign_keys = ON;

-- Limpieza previa para garantizar reproducibilidad en ejecuciones limpias
DROP TABLE IF EXISTS empleados;
DROP TABLE IF EXISTS departamentos;
DROP TABLE IF EXISTS ciudades;

-- 1. Tabla de Catálogo: Departamentos
CREATE TABLE departamentos (
    id_departamento INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_departamento TEXT NOT NULL UNIQUE
);

-- 2. Tabla de Catálogo: Ciudades
CREATE TABLE ciudades (
    id_ciudad INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_ciudad TEXT NOT NULL UNIQUE
);

-- 3. Tabla Principal: Empleados (Datos Limpios y Transformados)
CREATE TABLE empleados (
    id_empleado TEXT PRIMARY KEY,
    edad INTEGER NOT NULL CHECK (edad BETWEEN 18 AND 80),
    id_departamento INTEGER NOT NULL,
    id_ciudad INTEGER NOT NULL,
    salario REAL NOT NULL CHECK (salario > 0),
    experiencia_anios REAL NOT NULL CHECK (experiencia_anios >= 0),
    satisfaccion REAL CHECK (satisfaccion BETWEEN 0 AND 10),
    fecha_ingreso TEXT, -- Formato ISO-8601 (YYYY-MM-DD)
    
    -- Variables derivadas
    rango_edad TEXT NOT NULL,
    salario_por_anio_exp REAL NOT NULL,
    alta_satisfaccion INTEGER NOT NULL CHECK (alta_satisfaccion IN (0, 1)),
    
    -- Claves foráneas
    FOREIGN KEY (id_departamento) REFERENCES departamentos(id_departamento),
    FOREIGN KEY (id_ciudad) REFERENCES ciudades(id_ciudad)
);

-- 4. Índices para optimizar filtros y agrupaciones frecuentes
CREATE INDEX idx_empleados_departamento ON empleados(id_departamento);
CREATE INDEX idx_empleados_ciudad ON empleados(id_ciudad);
CREATE INDEX idx_empleados_rango_edad ON empleados(rango_edad);