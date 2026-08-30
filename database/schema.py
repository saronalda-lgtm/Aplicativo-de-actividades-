from database.database import obtener_conexion, hay_conexion_nube


def crear_tablas():
    """
    Crea todas las tablas del sistema TechLog si no existen todavía.
    Funciona tanto con SQLite local como con PostgreSQL en la nube.
    """

    conexion = obtener_conexion()
    cursor = conexion.cursor()
    postgres = hay_conexion_nube()

    # En SQLite, el id autoincremental se declara distinto que en
    # PostgreSQL. Igual pasa con el tipo de fecha/hora.
    tipo_id = "SERIAL PRIMARY KEY" if postgres else "INTEGER PRIMARY KEY AUTOINCREMENT"
    tipo_fecha_hora = "TIMESTAMP" if postgres else "DATETIME"

    # ---------------------------------------------------------
    # TECNICOS
    # ---------------------------------------------------------

    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS tecnicos (
            id {tipo_id},
            nombre TEXT NOT NULL,
            identificacion TEXT,
            cargo TEXT,
            activo INTEGER NOT NULL DEFAULT 1,
            fecha_creacion {tipo_fecha_hora} DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ---------------------------------------------------------
    # PROYECTOS
    # ---------------------------------------------------------

    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS proyectos (
            id {tipo_id},
            nombre TEXT NOT NULL UNIQUE,
            descripcion TEXT,
            activo INTEGER NOT NULL DEFAULT 1,
            fecha_creacion {tipo_fecha_hora} DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ---------------------------------------------------------
    # UBICACIONES
    # ---------------------------------------------------------

    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS ubicaciones (
            id {tipo_id},
            proyecto_id INTEGER NOT NULL,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            activo INTEGER NOT NULL DEFAULT 1,

            FOREIGN KEY (proyecto_id)
                REFERENCES proyectos(id)
        )
    """)

    # ---------------------------------------------------------
    # SISTEMAS
    # ---------------------------------------------------------

    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS sistemas (
            id {tipo_id},
            nombre TEXT NOT NULL UNIQUE,
            descripcion TEXT,
            activo INTEGER NOT NULL DEFAULT 1
        )
    """)

    # ---------------------------------------------------------
    # EQUIPOS
    # ---------------------------------------------------------

    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS equipos (
            id {tipo_id},
            sistema_id INTEGER NOT NULL,
            proyecto_id INTEGER NOT NULL,
            ubicacion_id INTEGER,
            nombre TEXT NOT NULL,
            marca TEXT,
            modelo TEXT,
            serial TEXT,
            descripcion TEXT,
            activo INTEGER NOT NULL DEFAULT 1,

            FOREIGN KEY (sistema_id)
                REFERENCES sistemas(id),

            FOREIGN KEY (proyecto_id)
                REFERENCES proyectos(id),

            FOREIGN KEY (ubicacion_id)
                REFERENCES ubicaciones(id)
        )
    """)

    # ---------------------------------------------------------
    # TIPOS DE ACTIVIDAD
    # ---------------------------------------------------------

    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS tipos_actividad (
            id {tipo_id},
            nombre TEXT NOT NULL UNIQUE,
            descripcion TEXT,
            activo INTEGER NOT NULL DEFAULT 1
        )
    """)

    # ---------------------------------------------------------
    # RESULTADOS
    # ---------------------------------------------------------

    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS resultados (
            id {tipo_id},
            nombre TEXT NOT NULL UNIQUE,
            descripcion TEXT,
            activo INTEGER NOT NULL DEFAULT 1
        )
    """)

    # ---------------------------------------------------------
    # TAREAS (agenda de trabajo futuro)
    # ---------------------------------------------------------

    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS tareas (
            id {tipo_id},
            fecha TEXT NOT NULL,
            titulo TEXT NOT NULL,
            descripcion TEXT,
            proyecto_id INTEGER,
            tecnico_id INTEGER,
            completada INTEGER NOT NULL DEFAULT 0,
            fecha_creacion {tipo_fecha_hora} DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (proyecto_id) REFERENCES proyectos(id),
            FOREIGN KEY (tecnico_id) REFERENCES tecnicos(id)
        )
    """)

    # ---------------------------------------------------------
    # ACTIVIDADES
    # ---------------------------------------------------------

    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS actividades (
            id {tipo_id},

            tecnico_id INTEGER NOT NULL,
            proyecto_id INTEGER NOT NULL,
            ubicacion_id INTEGER,

            sistema_id INTEGER NOT NULL,
            equipo_id INTEGER,
            tipo_actividad_id INTEGER NOT NULL,

            fecha TEXT NOT NULL,
            hora_inicio TEXT NOT NULL,
            hora_fin TEXT,

            duracion_minutos INTEGER,

            tiene_caso INTEGER NOT NULL DEFAULT 0,
            numero_caso TEXT,

            descripcion TEXT NOT NULL,
            diagnostico TEXT,
            trabajo_realizado TEXT,
            resultado TEXT,
            observaciones TEXT,

            fecha_creacion {tipo_fecha_hora} DEFAULT CURRENT_TIMESTAMP,
            fecha_actualizacion {tipo_fecha_hora} DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (tecnico_id)
                REFERENCES tecnicos(id),

            FOREIGN KEY (proyecto_id)
                REFERENCES proyectos(id),

            FOREIGN KEY (ubicacion_id)
                REFERENCES ubicaciones(id),

            FOREIGN KEY (sistema_id)
                REFERENCES sistemas(id),

            FOREIGN KEY (equipo_id)
                REFERENCES equipos(id),

            FOREIGN KEY (tipo_actividad_id)
                REFERENCES tipos_actividad(id)
        )
    """)

    # ---------------------------------------------------------
    # EVIDENCIAS FOTOGRAFICAS
    # ---------------------------------------------------------

    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS evidencias (
            id {tipo_id},
            actividad_id INTEGER NOT NULL,
            nombre_archivo TEXT NOT NULL,
            descripcion TEXT,
            fecha_creacion {tipo_fecha_hora} DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (actividad_id) REFERENCES actividades(id)
        )
    """)

    # ---------------------------------------------------------
    # USUARIOS
    # ---------------------------------------------------------

    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS usuarios (
            id {tipo_id},
            nombre_usuario TEXT NOT NULL UNIQUE,
            nombre_completo TEXT,
            contraseña_hash TEXT NOT NULL,
            sal TEXT NOT NULL,
            rol TEXT NOT NULL DEFAULT 'tecnico',
            tecnico_id INTEGER,
            activo INTEGER NOT NULL DEFAULT 1,
            fecha_creacion {tipo_fecha_hora} DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (tecnico_id) REFERENCES tecnicos(id)
        )
    """)

    # ---------------------------------------------------------
    # AUDITORIA DE MODIFICACIONES
    # ---------------------------------------------------------

    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS auditoria (
            id {tipo_id},
            fecha_hora {tipo_fecha_hora} DEFAULT CURRENT_TIMESTAMP,
            usuario TEXT,
            accion TEXT NOT NULL,
            tabla_afectada TEXT NOT NULL,
            registro_id INTEGER,
            detalle TEXT
        )
    """)

    conexion.commit()

    # ---------------------------------------------------------
    # RESULTADOS POR DEFECTO (solo la primera vez)
    # ---------------------------------------------------------

    cursor.execute("SELECT COUNT(*) AS total FROM resultados")
    if cursor.fetchone()["total"] == 0:
        resultados_defecto = ["Operativo", "Pendiente", "Escalado", "En prueba", "No operativo"]
        for nombre in resultados_defecto:
            cursor.execute("INSERT INTO resultados (nombre) VALUES (?)", (nombre,))
        conexion.commit()

    # ---------------------------------------------------------
    # CATÁLOGOS PARA ACTIVIDADES ADMINISTRATIVAS (solo si faltan)
    # ---------------------------------------------------------

    cursor.execute("SELECT COUNT(*) AS total FROM proyectos WHERE nombre = 'Administrativo'")
    if cursor.fetchone()["total"] == 0:
        cursor.execute(
            "INSERT INTO proyectos (nombre, descripcion) VALUES (?, ?)",
            ("Administrativo", "Actividades internas de oficina: correos, reuniones, gestión de materiales, etc."),
        )

    cursor.execute("SELECT COUNT(*) AS total FROM sistemas WHERE nombre = 'Gestión administrativa'")
    if cursor.fetchone()["total"] == 0:
        cursor.execute(
            "INSERT INTO sistemas (nombre, descripcion) VALUES (?, ?)",
            ("Gestión administrativa", "Para actividades que no son de campo/técnicas."),
        )

    tipos_administrativos = [
        "Correo electrónico",
        "Reunión",
        "Llamada telefónica",
        "Recepción de materiales",
        "Entrega de materiales",
        "Gestión administrativa",
    ]
    for nombre_tipo in tipos_administrativos:
        cursor.execute("SELECT COUNT(*) AS total FROM tipos_actividad WHERE nombre = ?", (nombre_tipo,))
        if cursor.fetchone()["total"] == 0:
            cursor.execute("INSERT INTO tipos_actividad (nombre) VALUES (?)", (nombre_tipo,))

    conexion.commit()

    # ---------------------------------------------------------
    # USUARIO ADMINISTRADOR POR DEFECTO (solo la primera vez)
    # ---------------------------------------------------------

    cursor.execute("SELECT COUNT(*) AS total FROM usuarios")
    if cursor.fetchone()["total"] == 0:
        import hashlib
        import secrets

        sal = secrets.token_hex(16)
        hash_contraseña = hashlib.sha256((sal + "admin123").encode()).hexdigest()

        cursor.execute(
            """
            INSERT INTO usuarios (nombre_usuario, nombre_completo, contraseña_hash, sal, rol)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("admin", "Administrador", hash_contraseña, sal, "admin"),
        )
        conexion.commit()

    # ---------------------------------------------------------
    # MIGRACIONES: agregar columnas nuevas a bases de datos ya
    # existentes, sin borrar ningún dato.
    # ---------------------------------------------------------

    _agregar_columna_si_falta(cursor, "actividades", "codigo_grupo", "TEXT", postgres)
    _agregar_columna_si_falta(cursor, "actividades", "punto_intervenido", "TEXT", postgres)
    _agregar_columna_si_falta(cursor, "equipos", "referencia", "TEXT", postgres)
    conexion.commit()

    conexion.close()


def _agregar_columna_si_falta(cursor, tabla, columna, tipo_sql, postgres):
    """
    Agrega una columna a una tabla existente si todavía no existe.
    Permite evolucionar el esquema sin destruir datos ya guardados.
    """
    if postgres:
        cursor.execute(f"ALTER TABLE {tabla} ADD COLUMN IF NOT EXISTS {columna} {tipo_sql}")
        return

    cursor.execute(f"PRAGMA table_info({tabla})")
    columnas_existentes = [fila[1] for fila in cursor.fetchall()]

    if columna not in columnas_existentes:
        cursor.execute(f"ALTER TABLE {tabla} ADD COLUMN {columna} {tipo_sql}")


if __name__ == "__main__":
    crear_tablas()
    print("Base de datos TechLog creada correctamente.")
