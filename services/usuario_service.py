import hashlib
import secrets
from database.database import obtener_conexion


def _hash_contraseña(contraseña, sal):
    return hashlib.sha256((sal + contraseña).encode()).hexdigest()


def crear_usuario(nombre_usuario, contraseña, nombre_completo="", rol="tecnico", tecnico_id=None):
    nombre_usuario = nombre_usuario.strip().lower()

    if not nombre_usuario:
        raise ValueError("El nombre de usuario no puede estar vacío.")
    if len(contraseña) < 4:
        raise ValueError("La contraseña debe tener al menos 4 caracteres.")
    if rol not in ("admin", "tecnico"):
        raise ValueError("El rol debe ser 'admin' o 'tecnico'.")

    sal = secrets.token_hex(16)
    hash_contraseña = _hash_contraseña(contraseña, sal)

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO usuarios (nombre_usuario, nombre_completo, contraseña_hash, sal, rol, tecnico_id)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (nombre_usuario, nombre_completo.strip(), hash_contraseña, sal, rol, tecnico_id),
        )
        conexion.commit()
        return cursor.lastrowid

    except Exception as error:
        if "UNIQUE" in str(error):
            raise ValueError(f"Ya existe un usuario con el nombre '{nombre_usuario}'.")
        raise

    finally:
        conexion.close()


def verificar_credenciales(nombre_usuario, contraseña):
    """
    Devuelve el usuario (fila) si el nombre y la contraseña son correctos
    y el usuario está activo. Devuelve None si no coincide o está inactivo.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        "SELECT * FROM usuarios WHERE nombre_usuario = ? AND activo = 1",
        (nombre_usuario.strip().lower(),),
    )
    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        return None

    if _hash_contraseña(contraseña, fila["sal"]) != fila["contraseña_hash"]:
        return None

    return fila


def listar_usuarios(solo_activos=False):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    if solo_activos:
        cursor.execute("""
            SELECT u.*, t.nombre AS tecnico_nombre FROM usuarios u
            LEFT JOIN tecnicos t ON t.id = u.tecnico_id
            WHERE u.activo = 1 ORDER BY u.nombre_usuario
        """)
    else:
        cursor.execute("""
            SELECT u.*, t.nombre AS tecnico_nombre FROM usuarios u
            LEFT JOIN tecnicos t ON t.id = u.tecnico_id
            ORDER BY u.nombre_usuario
        """)

    filas = cursor.fetchall()
    conexion.close()
    return filas


def obtener_usuario(usuario_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))
    fila = cursor.fetchone()
    conexion.close()
    return fila


def cambiar_contraseña(usuario_id, nueva_contraseña):
    if len(nueva_contraseña) < 4:
        raise ValueError("La contraseña debe tener al menos 4 caracteres.")

    sal = secrets.token_hex(16)
    hash_contraseña = _hash_contraseña(nueva_contraseña, sal)

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        "UPDATE usuarios SET contraseña_hash = ?, sal = ? WHERE id = ?",
        (hash_contraseña, sal, usuario_id),
    )
    conexion.commit()
    conexion.close()


def actualizar_usuario(usuario_id, nombre_completo=None, rol=None, tecnico_id=None):
    actual = obtener_usuario(usuario_id)
    if actual is None:
        raise ValueError(f"No existe un usuario con id {usuario_id}.")

    nuevo_nombre_completo = nombre_completo if nombre_completo is not None else actual["nombre_completo"]
    nuevo_rol = rol if rol is not None else actual["rol"]
    nuevo_tecnico_id = tecnico_id if tecnico_id is not None else actual["tecnico_id"]

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        "UPDATE usuarios SET nombre_completo = ?, rol = ?, tecnico_id = ? WHERE id = ?",
        (nuevo_nombre_completo, nuevo_rol, nuevo_tecnico_id, usuario_id),
    )
    conexion.commit()
    conexion.close()


def desactivar_usuario(usuario_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("UPDATE usuarios SET activo = 0 WHERE id = ?", (usuario_id,))
    conexion.commit()
    conexion.close()


def activar_usuario(usuario_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("UPDATE usuarios SET activo = 1 WHERE id = ?", (usuario_id,))
    conexion.commit()
    conexion.close()
