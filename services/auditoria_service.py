from database.database import obtener_conexion


def registrar(usuario, accion, tabla_afectada, registro_id=None, detalle=""):
    """
    Guarda una entrada de auditoría. 'accion' típicamente es
    'creó', 'editó' o 'eliminó'.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        INSERT INTO auditoria (usuario, accion, tabla_afectada, registro_id, detalle)
        VALUES (?, ?, ?, ?, ?)
        """,
        (usuario or "desconocido", accion, tabla_afectada, registro_id, detalle),
    )
    conexion.commit()
    conexion.close()


def listar_auditoria(limite=300, usuario=None, tabla_afectada=None):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    condiciones = []
    parametros = []

    if usuario:
        condiciones.append("usuario = ?")
        parametros.append(usuario)

    if tabla_afectada:
        condiciones.append("tabla_afectada = ?")
        parametros.append(tabla_afectada)

    where_txt = f"WHERE {' AND '.join(condiciones)}" if condiciones else ""
    parametros.append(limite)

    cursor.execute(
        f"SELECT * FROM auditoria {where_txt} ORDER BY id DESC LIMIT ?",
        parametros,
    )
    filas = cursor.fetchall()
    conexion.close()
    return filas
