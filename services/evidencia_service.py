import shutil
from pathlib import Path
from datetime import datetime
from werkzeug.utils import secure_filename
from database.database import obtener_conexion, DATA_DIR

CARPETA_EVIDENCIAS = DATA_DIR / "evidencias"

# HU-04: solo se aceptan imágenes, y con un tamaño máximo razonable.
EXTENSIONES_PERMITIDAS = {".png", ".jpg", ".jpeg"}
TAMANO_MAXIMO_MB = 5


def _validar_archivo(ruta_origen):
    extension = ruta_origen.suffix.lower()
    if extension not in EXTENSIONES_PERMITIDAS:
        raise ValueError(
            f"Tipo de archivo no permitido ({extension or 'sin extensión'}). "
            f"Solo se aceptan imágenes: {', '.join(sorted(EXTENSIONES_PERMITIDAS))}."
        )

    tamano_mb = ruta_origen.stat().st_size / (1024 * 1024)
    if tamano_mb > TAMANO_MAXIMO_MB:
        raise ValueError(
            f"El archivo pesa {tamano_mb:.1f}MB, supera el máximo permitido de {TAMANO_MAXIMO_MB}MB."
        )


def agregar_evidencia(actividad_id, ruta_origen, descripcion=""):
    """
    Copia la foto indicada a la carpeta de evidencias de TechLog_Data
    (organizada por actividad) y guarda el registro en la base de datos.
    Devuelve el id de la evidencia creada.
    """
    ruta_origen = Path(ruta_origen)
    if not ruta_origen.exists():
        raise ValueError("El archivo seleccionado no existe.")

    _validar_archivo(ruta_origen)

    carpeta_actividad = CARPETA_EVIDENCIAS / str(actividad_id)
    carpeta_actividad.mkdir(parents=True, exist_ok=True)

    marca_tiempo = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_sano = secure_filename(ruta_origen.name) or "evidencia"
    nombre_final = f"{marca_tiempo}_{nombre_sano}"
    destino = carpeta_actividad / nombre_final

    shutil.copy2(ruta_origen, destino)

    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO evidencias (actividad_id, nombre_archivo, descripcion) VALUES (?, ?, ?)",
        (actividad_id, nombre_final, descripcion.strip()),
    )
    conexion.commit()
    nuevo_id = cursor.lastrowid
    conexion.close()

    return nuevo_id


def listar_evidencias(actividad_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "SELECT * FROM evidencias WHERE actividad_id = ? ORDER BY id", (actividad_id,)
    )
    filas = cursor.fetchall()
    conexion.close()
    return filas


def ruta_completa(actividad_id, nombre_archivo):
    return CARPETA_EVIDENCIAS / str(actividad_id) / nombre_archivo


def eliminar_evidencia(evidencia_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM evidencias WHERE id = ?", (evidencia_id,))
    fila = cursor.fetchone()

    if fila is not None:
        ruta = ruta_completa(fila["actividad_id"], fila["nombre_archivo"])
        if ruta.exists():
            ruta.unlink()

        cursor.execute("DELETE FROM evidencias WHERE id = ?", (evidencia_id,))
        conexion.commit()

    conexion.close()
