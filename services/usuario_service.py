
import hashlib
import secrets
from werkzeug.security import generate_password_hash, check_password_hash
from database.database import obtener_conexion

LONGITUD_MINIMA_CONTRASEÑA = 8


def _hash_contraseña(contraseña, sal):
    """Esquema ANTIGUO (SHA-256 + sal), mantenido solo para poder verificar
    contraseñas creadas antes de esta corrección. NO se usa para contraseñas nuevas."""
    return hashlib.sha256((sal + contraseña).encode()).hexdigest()


def _es_hash_fuerte(valor):
    """Los hashes generados por Werkzeug (scrypt/pbkdf2) siempre traen el
    método como prefijo, ej: 'scrypt:32768:8:1$...'. Los antiguos (SHA-256
    en hexadecimal puro) nunca tienen ':' en el valor."""
    return isinstance(valor, str) and ":" in valor


def _validar_fortaleza(contraseña):
    if len(contraseña) < LONGITUD_MINIMA_CONTRASEÑA:
        raise ValueError(f"La contraseña debe tener al menos {LONGITUD_MINIMA_CONTRASEÑA} caracteres.")


def crear_usuario(nombre_usuario, contraseña, nombre_completo="", rol="tecnico", tecnico_id=None):
    nombre_usuario = nombre_usuario.strip().lower()

    if not nombre_usuario:
        raise ValueError("El nombre de usuario no puede estar vacío.")
    _validar_fortaleza(contraseña)
    if rol not in ("admin", "tecnico"):
        raise ValueError("El rol debe ser 'admin' o 'tecnico'.")

    hash_contraseña = generate_password_hash(contraseña)

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO usuarios (nombre_usuario, nombre_completo, contraseña_hash, sal, rol, tecnico_id)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (nombre_usuario, nombre_completo.strip(), hash_contraseña, "", rol, tecnico_id),
        )
        conexion.commit()
        return cursor.lastrowid

    except Exception as error:
        if "UNIQUE" in str(error):
            raise ValueError(f"Ya existe un usuario con el nombre '{nombre_usuario}'.")
        raise

    finally:
        conexion.close()


def _actualizar_hash_directo(usuario_id, contraseña):
    """Guarda el hash fuerte sin pasar por la validación de longitud —
    se usa para actualizar en silencio contraseñas antiguas ya válidas
    al iniciar sesión, sin rechazar contraseñas cortas creadas antes de
    esta corrección."""
    hash_contraseña = generate_password_hash(contraseña)
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "UPDATE usuarios SET contraseña_hash = ?, sal = ? WHERE id = ?",
        (hash_contraseña, "", usuario_id),
    )
    conexion.commit()
    conexion.close()


def verificar_credenciales(nombre_usuario, contraseña):
    """
    Devuelve el usuario (fila) si el nombre y la contraseña son correctos
    y el usuario está activo. Devuelve None si no coincide o está inactivo.

    Si el usuario todavía tiene una contraseña con el esquema antiguo
    (SHA-256 + sal), y la contraseña es correcta, se actualiza en silencio
    al esquema fuerte (scrypt) para que quede protegida a partir de ahora.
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

    hash_guardado = fila["contraseña_hash"]

    if _es_hash_fuerte(hash_guardado):
        if not check_password_hash(hash_guardado, contraseña):
            return None
    else:
        # Esquema antiguo: verificar con SHA-256 + sal.
        if _hash_contraseña(contraseña, fila["sal"]) != hash_guardado:
            return None
        # Contraseña correcta con esquema antiguo: actualizarla en silencio.
        _actualizar_hash_directo(fila["id"], contraseña)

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
    _validar_fortaleza(nueva_contraseña)
    hash_contraseña = generate_password_hash(nueva_contraseña)

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        "UPDATE usuarios SET contraseña_hash = ?, sal = ? WHERE id = ?",
        (hash_contraseña, "", usuario_id),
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
