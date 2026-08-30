import shutil
from pathlib import Path
from datetime import datetime
from database.database import DATA_DIR, DATABASE_PATH

CARPETA_BACKUPS = DATA_DIR / "backups"


def crear_backup():
    """
    Copia la base de datos actual a la carpeta de backups, con
    fecha y hora en el nombre. Devuelve la ruta del archivo creado.
    """
    CARPETA_BACKUPS.mkdir(parents=True, exist_ok=True)

    if not DATABASE_PATH.exists():
        raise ValueError("Todavía no existe una base de datos para respaldar.")

    marca_tiempo = datetime.now().strftime("%Y%m%d_%H%M%S")
    destino = CARPETA_BACKUPS / f"techlog_backup_{marca_tiempo}.db"

    shutil.copy2(DATABASE_PATH, destino)
    return destino


def listar_backups():
    """
    Devuelve la lista de copias de seguridad existentes, más recientes primero.
    """
    CARPETA_BACKUPS.mkdir(parents=True, exist_ok=True)

    archivos = sorted(
        CARPETA_BACKUPS.glob("techlog_backup_*.db"),
        key=lambda p: p.stat().st_mtime, reverse=True,
    )
    return archivos


def restaurar_backup(ruta_backup):
    """
    Reemplaza la base de datos actual por la copia de seguridad indicada.
    Antes de restaurar, guarda automáticamente la base actual como
    respaldo de seguridad (por si acaso).
    """
    ruta_backup = Path(ruta_backup)
    if not ruta_backup.exists():
        raise ValueError("El archivo de copia de seguridad no existe.")

    if DATABASE_PATH.exists():
        marca_tiempo = datetime.now().strftime("%Y%m%d_%H%M%S")
        respaldo_previo = CARPETA_BACKUPS / f"techlog_antes_de_restaurar_{marca_tiempo}.db"
        shutil.copy2(DATABASE_PATH, respaldo_previo)

    shutil.copy2(ruta_backup, DATABASE_PATH)


def eliminar_backup(ruta_backup):
    ruta_backup = Path(ruta_backup)
    if ruta_backup.exists():
        ruta_backup.unlink()
