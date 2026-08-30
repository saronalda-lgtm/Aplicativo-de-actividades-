import sqlite3
import os
from pathlib import Path


# La base de datos LOCAL vive fuera de la carpeta de código, en el
# perfil del usuario. Así, aunque actualices o muevas la carpeta
# TechLog, tus datos nunca se pierden ni se duplican.
DATA_DIR = Path.home() / "TechLog_Data"
DATABASE_PATH = DATA_DIR / "techlog.db"

# Si este archivo existe y tiene una URL de conexión de PostgreSQL,
# TechLog usa esa base de datos EN LA NUBE en vez de la local — así
# el programa de escritorio y la versión web/celular comparten
# exactamente los mismos datos en tiempo real.
ARCHIVO_CONEXION_NUBE = DATA_DIR / "conexion_nube.txt"


def _leer_url_nube():
    # 1. Variable de entorno (forma recomendada para servidores web,
    #    como PythonAnywhere, Render, etc. — se configura desde el
    #    panel del hosting, sin subir contraseñas en un archivo).
    variable_entorno = os.environ.get("TECHLOG_DATABASE_URL")
    if variable_entorno:
        return variable_entorno.strip()

    # 2. Archivo de texto local (forma usada por el programa de
    #    escritorio en la PC del técnico).
    if ARCHIVO_CONEXION_NUBE.exists():
        contenido = ARCHIVO_CONEXION_NUBE.read_text(encoding="utf-8").strip()
        if contenido:
            return contenido

    return None


def hay_conexion_nube():
    """
    True si TechLog está configurado para usar una base de datos en
    la nube (PostgreSQL) en vez del archivo SQLite local.
    """
    return _leer_url_nube() is not None


class _CursorCompat:
    """
    Envuelve un cursor de psycopg2 (PostgreSQL) para que se comporte
    igual que uno de sqlite3: acepta placeholders '?' (en vez de '%s')
    y expone .lastrowid después de un INSERT, agregando automáticamente
    "RETURNING id" cuando hace falta.
    """

    def __init__(self, cursor_real):
        self._cursor = cursor_real
        self.lastrowid = None

    def execute(self, sql, parametros=()):
        sql_pg = sql.replace("?", "%s")
        es_insert = sql_pg.strip().upper().startswith("INSERT")
        ya_tiene_returning = "RETURNING" in sql_pg.upper()

        if es_insert and not ya_tiene_returning:
            sql_pg = sql_pg.rstrip().rstrip(";") + " RETURNING id"
            self._cursor.execute(sql_pg, parametros)
            try:
                fila = self._cursor.fetchone()
                self.lastrowid = fila["id"] if fila else None
            except Exception:
                self.lastrowid = None
        else:
            self._cursor.execute(sql_pg, parametros)

        return self

    def fetchone(self):
        return self._cursor.fetchone()

    def fetchall(self):
        return self._cursor.fetchall()

    def __getattr__(self, nombre):
        return getattr(self._cursor, nombre)


class _ConexionCompat:
    """
    Envuelve una conexión de psycopg2 para que se comporte igual que
    una de sqlite3 (mismo patrón: obtener_conexion().cursor(), etc.)
    """

    def __init__(self, conexion_real):
        self._conexion = conexion_real

    def cursor(self):
        return _CursorCompat(self._conexion.cursor())

    def commit(self):
        self._conexion.commit()

    def close(self):
        self._conexion.close()

    def execute(self, *args, **kwargs):
        # Compatibilidad con conexion.execute("PRAGMA ...") de SQLite,
        # que no aplica en PostgreSQL (las FK siempre están activas).
        pass


def obtener_conexion():
    """
    Crea y devuelve una conexión a la base de datos.

    - Si hay una URL de nube configurada (conexion_nube.txt), se
      conecta a PostgreSQL — compartida entre escritorio y celular.
    - Si no, usa el archivo SQLite local (comportamiento de siempre).
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    url_nube = _leer_url_nube()

    if url_nube:
        import psycopg2
        import psycopg2.extras

        conexion_pg = psycopg2.connect(url_nube, cursor_factory=psycopg2.extras.RealDictCursor)
        return _ConexionCompat(conexion_pg)

    conexion = sqlite3.connect(DATABASE_PATH)

    # Permite acceder a las columnas por nombre.
    conexion.row_factory = sqlite3.Row

    # Activa las claves foráneas de SQLite.
    conexion.execute("PRAGMA foreign_keys = ON")

    return conexion
