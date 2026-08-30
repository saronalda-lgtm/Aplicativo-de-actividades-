import shutil
from pathlib import Path
from datetime import datetime
from database.database import obtener_conexion, DATA_DIR

CARPETA_EVIDENCIAS = DATA_DIR / "evidencias"


def agregar_evidencia(actividad_id, ruta_origen, descripcion=""):
    """
    Copia la foto indicada a la carpeta de evidencias de TechLog_Data
    (organizada por actividad) y guarda el registro en la base de datos.
    Devuelve el id de la evidencia creada.
    """
    ruta_origen = Path(ruta_origen)
    if not ruta_origen.exists():
        raise ValueError("El archivo seleccionado no existe.")

    carpeta_actividad = CARPETA_EVIDENCIAS / str(actividad_id)
    carpeta_actividad.mkdir(parents=True, exist_ok=True)

    marca_tiempo = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_final = f"{marca_tiempo}_{ruta_origen.name}"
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
