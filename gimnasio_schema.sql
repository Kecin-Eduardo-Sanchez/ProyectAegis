-- ===============================================
-- ESQUEMA DE BASE DE DATOS DEL GIMNASIO (SQLite)
-- ===============================================

-- Tabla Roles
CREATE TABLE IF NOT EXISTS Roles (
    id_rol INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL
);

-- Tabla Objetivos
CREATE TABLE IF NOT EXISTS Objetivos (
    id_objetivo INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL
);

-- Tabla Usuarios
CREATE TABLE IF NOT EXISTS Usuarios (
    id_usuario INTEGER PRIMARY KEY,         -- Cédula
    nombres TEXT NOT NULL,
    apellidos TEXT NOT NULL,
    fecha_nacimiento TEXT NOT NULL,
    peso REAL,
    altura REAL,
    objetivo_id INTEGER,
    disponibilidad TEXT,
    rol_id INTEGER,
    correo TEXT UNIQUE NOT NULL,
    contraseña TEXT NOT NULL,
    FOREIGN KEY (objetivo_id) REFERENCES Objetivos(id_objetivo),
    FOREIGN KEY (rol_id) REFERENCES Roles(id_rol)
);

-- Tabla Ejercicios
CREATE TABLE IF NOT EXISTS Ejercicios (
    id_ejercicio INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    tipo TEXT CHECK(tipo IN ('jalón','empuje','pierna','cardio')) NOT NULL,
    estimulo_principal TEXT NOT NULL,
    estimulo_secundario TEXT
);

-- Tabla Rutinas
CREATE TABLE IF NOT EXISTS Rutinas (
    id_rutina INTEGER PRIMARY KEY AUTOINCREMENT,
    objetivo_id INTEGER,
    dias INTEGER NOT NULL,
    descripcion TEXT,
    FOREIGN KEY (objetivo_id) REFERENCES Objetivos(id_objetivo)
);

-- Tabla Rutina Detallada
CREATE TABLE IF NOT EXISTS RutinaDetallada (
    id_detalle INTEGER PRIMARY KEY AUTOINCREMENT,
    id_rutina INTEGER,
    dia INTEGER NOT NULL,
    id_ejercicio INTEGER,
    series INTEGER,
    repeticiones INTEGER,
    peso_recomendado REAL,
    descanso_segundos INTEGER,
    FOREIGN KEY (id_rutina) REFERENCES Rutinas(id_rutina),
    FOREIGN KEY (id_ejercicio) REFERENCES Ejercicios(id_ejercicio)
);

-- Tabla UsuarioRutina
CREATE TABLE IF NOT EXISTS UsuarioRutina (
    id_usuario INTEGER,
    id_rutina INTEGER,
    fecha_asignacion TEXT NOT NULL,
    PRIMARY KEY (id_usuario, id_rutina),
    FOREIGN KEY (id_usuario) REFERENCES Usuarios(id_usuario),
    FOREIGN KEY (id_rutina) REFERENCES Rutinas(id_rutina)
);
