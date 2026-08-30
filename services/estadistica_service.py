from datetime import datetime
from database.database import obtener_conexion


def formatear_duracion(minutos):
    """
    Convierte minutos totales en un texto legible tipo "3h 45m".
    """
    if not minutos:
        return "0h 0m"

    horas = minutos // 60
    resto = minutos % 60
    return f"{horas}h {resto}m"


def _condiciones_filtro(proyecto_id, sistema_id, alias="a"):
    condiciones = []
    parametros = []

    if proyecto_id is not None:
        condiciones.append(f"{alias}.proyecto_id = ?")
        parametros.append(proyecto_id)

    if sistema_id is not None:
        condiciones.append(f"{alias}.sistema_id = ?")
        parametros.append(sistema_id)

    return condiciones, parametros


def resumen_general(proyecto_id=None, sistema_id=None):
    """
    Totales generales: actividades, tiempo invertido, con/sin caso.
    Puede filtrarse por proyecto y/o sistema.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    condiciones, parametros = _condiciones_filtro(proyecto_id, sistema_id)
    where_txt = f"WHERE {' AND '.join(condiciones)}" if condiciones else ""

    cursor.execute(
        f"""
        SELECT COUNT(*) AS total, SUM(COALESCE(duracion_minutos, 0)) AS minutos
        FROM actividades a
        {where_txt}
        """,
        parametros,
    )
    fila = cursor.fetchone()
    total_actividades = fila["total"] or 0
    minutos_totales = fila["minutos"] or 0

    condiciones_caso = condiciones + ["a.tiene_caso = 1"]
    cursor.execute(
        f"""
        SELECT COUNT(*) AS cantidad FROM actividades a
        WHERE {' AND '.join(condiciones_caso)}
        """,
        parametros,
    )
    con_caso = cursor.fetchone()["cantidad"] or 0

    conexion.close()

    return {
        "total_actividades": total_actividades,
        "minutos_totales": minutos_totales,
        "con_caso": con_caso,
        "sin_caso": total_actividades - con_caso,
    }


def tiempo_por_proyecto(sistema_id=None):
    """
    Devuelve, por cada proyecto: cantidad de actividades y minutos totales.
    Puede filtrarse por sistema.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    condicion_sistema = "AND a.sistema_id = ?" if sistema_id is not None else ""
    parametros = [sistema_id] if sistema_id is not None else []

    cursor.execute(f"""
        SELECT
            p.nombre AS proyecto,
            COUNT(a.id) AS cantidad,
            SUM(COALESCE(a.duracion_minutos, 0)) AS minutos
        FROM proyectos p
        LEFT JOIN actividades a ON a.proyecto_id = p.id {condicion_sistema}
        GROUP BY p.id
        HAVING COUNT(a.id) > 0
        ORDER BY minutos DESC
    """, parametros)
    filas = cursor.fetchall()
    conexion.close()

    return filas


def tiempo_por_tecnico(proyecto_id=None, sistema_id=None):
    """
    Devuelve, por cada técnico: cantidad de actividades y minutos totales.
    Puede filtrarse por proyecto y/o sistema.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    condiciones, parametros = _condiciones_filtro(proyecto_id, sistema_id)
    condicion_txt = ("AND " + " AND ".join(condiciones)) if condiciones else ""

    cursor.execute(f"""
        SELECT
            t.nombre AS tecnico,
            COUNT(a.id) AS cantidad,
            SUM(COALESCE(a.duracion_minutos, 0)) AS minutos
        FROM tecnicos t
        LEFT JOIN actividades a ON a.tecnico_id = t.id {condicion_txt}
        GROUP BY t.id
        HAVING COUNT(a.id) > 0
        ORDER BY minutos DESC
    """, parametros)
    filas = cursor.fetchall()
    conexion.close()

    return filas


def actividades_por_fecha(proyecto_id=None, sistema_id=None):
    """
    Devuelve un diccionario {fecha_texto (DD/MM/AAAA): cantidad_actividades}
    para poder pintar el calendario. Puede filtrarse por proyecto y/o sistema.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    condiciones, parametros = _condiciones_filtro(proyecto_id, sistema_id)
    condiciones.append("fecha IS NOT NULL AND fecha != ''")
    where_txt = f"WHERE {' AND '.join(condiciones)}"

    cursor.execute(f"""
        SELECT fecha, COUNT(*) AS cantidad
        FROM actividades a
        {where_txt}
        GROUP BY fecha
    """, parametros)
    filas = cursor.fetchall()
    conexion.close()

    resultado = {}
    for fila in filas:
        resultado[fila["fecha"]] = fila["cantidad"]

    return resultado


def actividades_del_mes(anio, mes, proyecto_id=None, sistema_id=None):
    """
    Filtra actividades_por_fecha() para un año y mes específicos.
    Devuelve {dia (int): cantidad}.
    """
    todas = actividades_por_fecha(proyecto_id=proyecto_id, sistema_id=sistema_id)
    resultado = {}

    for fecha_texto, cantidad in todas.items():
        try:
            fecha = datetime.strptime(fecha_texto, "%d/%m/%Y")
        except ValueError:
            continue

        if fecha.year == anio and fecha.month == mes:
            resultado[fecha.day] = resultado.get(fecha.day, 0) + cantidad

    return resultado


def _minutos_desde_medianoche(hora_texto):
    try:
        t = datetime.strptime(hora_texto, "%H:%M")
        return t.hour * 60 + t.minute
    except (ValueError, TypeError):
        return None


def tiempo_real_trabajado(proyecto_id=None, sistema_id=None):
    """
    Calcula el tiempo realmente trabajado, fusionando los rangos de
    horas que se solapan para un mismo técnico en un mismo día (por
    ejemplo, si atendió dos actividades en paralelo mientras esperaba
    algo en la primera). Evita que el tiempo total se duplique cuando
    dos actividades ocurrieron en el mismo lapso.

    Devuelve un entero: minutos totales de tiempo real trabajado.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    condiciones, parametros = _condiciones_filtro(proyecto_id, sistema_id)
    condiciones.append("hora_inicio IS NOT NULL AND hora_inicio != ''")
    condiciones.append("hora_fin IS NOT NULL AND hora_fin != ''")
    where_txt = f"WHERE {' AND '.join(condiciones)}"

    cursor.execute(f"""
        SELECT tecnico_id, fecha, hora_inicio, hora_fin, codigo_grupo
        FROM actividades a
        {where_txt}
    """, parametros)
    filas = cursor.fetchall()
    conexion.close()

    # Agrupar intervalos por (técnico, fecha)
    grupos = {}
    for fila in filas:
        inicio = _minutos_desde_medianoche(fila["hora_inicio"])
        fin = _minutos_desde_medianoche(fila["hora_fin"])
        if inicio is None or fin is None:
            continue
        if fin < inicio:
            fin += 24 * 60  # cruza medianoche

        codigo = (fila["codigo_grupo"] or "").strip() if "codigo_grupo" in fila.keys() else ""

        clave = (fila["tecnico_id"], fila["fecha"])
        grupos.setdefault(clave, []).append((inicio, fin, codigo))

    minutos_totales = 0
    for intervalos in grupos.values():
        # Paso 1: las actividades que comparten el mismo código de grupo
        # (asignado a mano por el técnico) se fusionan en un solo bloque,
        # sin importar si sus horas coinciden exactamente.
        por_codigo = {}
        sin_codigo = []
        for inicio, fin, codigo in intervalos:
            if codigo:
                if codigo in por_codigo:
                    a, b = por_codigo[codigo]
                    por_codigo[codigo] = (min(a, inicio), max(b, fin))
                else:
                    por_codigo[codigo] = (inicio, fin)
            else:
                sin_codigo.append((inicio, fin))

        intervalos_finales = list(por_codigo.values()) + sin_codigo

        # Paso 2: fusionar además cualquier intervalo que se solape
        # numéricamente (aunque no comparta código).
        intervalos_finales.sort()
        inicio_actual, fin_actual = intervalos_finales[0]

        for inicio, fin in intervalos_finales[1:]:
            if inicio <= fin_actual:
                fin_actual = max(fin_actual, fin)
            else:
                minutos_totales += fin_actual - inicio_actual
                inicio_actual, fin_actual = inicio, fin

        minutos_totales += fin_actual - inicio_actual

    return minutos_totales


def tiempo_real_por_tecnico(proyecto_id=None, sistema_id=None):
    """
    Igual que tiempo_real_trabajado(), pero desglosado por técnico:
    fusiona las horas que se solapan (o comparten código de grupo)
    para cada técnico en cada día, y suma el resultado por técnico.
    Devuelve una lista de diccionarios: {tecnico, cantidad, minutos}.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    condiciones, parametros = _condiciones_filtro(proyecto_id, sistema_id)
    where_txt = f"WHERE {' AND '.join(condiciones)}" if condiciones else ""

    # Cantidad total de actividades por técnico (tengan o no horas registradas)
    cursor.execute(f"""
        SELECT a.tecnico_id, t.nombre AS tecnico_nombre, COUNT(*) AS cantidad
        FROM actividades a
        LEFT JOIN tecnicos t ON t.id = a.tecnico_id
        {where_txt}
        GROUP BY a.tecnico_id, t.nombre
    """, parametros)
    info_tecnicos = {
        fila["tecnico_id"]: (fila["tecnico_nombre"], fila["cantidad"]) for fila in cursor.fetchall()
    }

    # Intervalos de hora, para fusionar solapes
    condiciones_horas = condiciones + [
        "hora_inicio IS NOT NULL AND hora_inicio != ''",
        "hora_fin IS NOT NULL AND hora_fin != ''",
    ]
    where_horas = f"WHERE {' AND '.join(condiciones_horas)}"

    cursor.execute(f"""
        SELECT a.tecnico_id, a.fecha, a.hora_inicio, a.hora_fin, a.codigo_grupo
        FROM actividades a
        {where_horas}
    """, parametros)
    filas = cursor.fetchall()
    conexion.close()

    grupos = {}
    for fila in filas:
        inicio = _minutos_desde_medianoche(fila["hora_inicio"])
        fin = _minutos_desde_medianoche(fila["hora_fin"])
        if inicio is None or fin is None:
            continue
        if fin < inicio:
            fin += 24 * 60

        codigo = (fila["codigo_grupo"] or "").strip() if "codigo_grupo" in fila.keys() else ""
        clave = (fila["tecnico_id"], fila["fecha"])
        grupos.setdefault(clave, []).append((inicio, fin, codigo))

    minutos_por_tecnico = {}
    for (tecnico_id, fecha), intervalos in grupos.items():
        por_codigo = {}
        sin_codigo = []
        for inicio, fin, codigo in intervalos:
            if codigo:
                if codigo in por_codigo:
                    a, b = por_codigo[codigo]
                    por_codigo[codigo] = (min(a, inicio), max(b, fin))
                else:
                    por_codigo[codigo] = (inicio, fin)
            else:
                sin_codigo.append((inicio, fin))

        intervalos_finales = list(por_codigo.values()) + sin_codigo
        intervalos_finales.sort()
        inicio_actual, fin_actual = intervalos_finales[0]
        total_dia = 0

        for inicio, fin in intervalos_finales[1:]:
            if inicio <= fin_actual:
                fin_actual = max(fin_actual, fin)
            else:
                total_dia += fin_actual - inicio_actual
                inicio_actual, fin_actual = inicio, fin

        total_dia += fin_actual - inicio_actual
        minutos_por_tecnico[tecnico_id] = minutos_por_tecnico.get(tecnico_id, 0) + total_dia

    resultado = []
    for tecnico_id, (nombre, cantidad) in info_tecnicos.items():
        resultado.append({
            "tecnico": nombre,
            "cantidad": cantidad,
            "minutos": minutos_por_tecnico.get(tecnico_id, 0),
        })

    resultado.sort(key=lambda d: -d["minutos"])
    return resultado
