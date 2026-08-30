from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer,
)

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

import csv
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


def _campos_informe(detalle):
    """
    Construye la lista de pares (etiqueta, valor) a partir de una fila
    de actividad_service.obtener_actividad_detalle().
    """
    caso = detalle["numero_caso"] if detalle["tiene_caso"] else "Sin caso formal"
    duracion = f"{detalle['duracion_minutos']} minutos" if detalle["duracion_minutos"] is not None else "—"

    return [
        ("ID de actividad", f"#{detalle['id']}"),
        ("Fecha", detalle["fecha"] or "—"),
        ("Técnico", detalle["tecnico_nombre"] or "—"),
        ("Proyecto", detalle["proyecto_nombre"] or "—"),
        ("Ubicación", detalle["ubicacion_nombre"] or "—"),
        ("Sistema", detalle["sistema_nombre"] or "—"),
        ("Equipo", detalle["equipo_nombre"] or "—"),
        ("Marca / Modelo / Serial", " / ".join(
            filter(None, [detalle["equipo_marca"], detalle["equipo_modelo"], detalle["equipo_serial"]])
        ) or "—"),
        ("Tipo de actividad", detalle["tipo_actividad_nombre"] or "—"),
        ("Hora inicio", detalle["hora_inicio"] or "—"),
        ("Hora fin", detalle["hora_fin"] or "—"),
        ("Duración", duracion),
        ("Caso", caso),
        ("Resultado", detalle["resultado"] or "—"),
    ]


def exportar_pdf(detalle, ruta_destino):
    """
    Genera un informe en PDF de la actividad en la ruta indicada.
    """
    documento = SimpleDocTemplate(
        ruta_destino, pagesize=letter,
        topMargin=2 * cm, bottomMargin=2 * cm, leftMargin=2 * cm, rightMargin=2 * cm,
    )
    estilos = getSampleStyleSheet()
    estilo_titulo = ParagraphStyle(
        "TituloInforme", parent=estilos["Title"], fontSize=16, spaceAfter=10,
    )
    estilo_seccion = ParagraphStyle(
        "Seccion", parent=estilos["Heading3"], spaceBefore=12, spaceAfter=4,
    )
    estilo_normal = estilos["Normal"]

    elementos = []
    elementos.append(Paragraph("TechLog - Informe de Actividad Técnica", estilo_titulo))
    elementos.append(Spacer(1, 6))

    datos_tabla = [[etiqueta, valor] for etiqueta, valor in _campos_informe(detalle)]
    tabla = Table(datos_tabla, colWidths=[5 * cm, 10.5 * cm])
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f0f0f0")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elementos.append(tabla)

    for titulo_seccion, campo in [
        ("Descripción", detalle["descripcion"]),
        ("Diagnóstico", detalle["diagnostico"]),
        ("Trabajo realizado", detalle["trabajo_realizado"]),
        ("Observaciones (mejora / cambio sugerido)", detalle["observaciones"]),
    ]:
        elementos.append(Paragraph(titulo_seccion, estilo_seccion))
        elementos.append(Paragraph((campo or "—").replace("\n", "<br/>"), estilo_normal))

    documento.build(elementos)


def exportar_word(detalle, ruta_destino):
    """
    Genera un informe en Word (.docx) de la actividad en la ruta indicada.
    """
    documento = Document()

    titulo = documento.add_heading("TechLog - Informe de Actividad Técnica", level=1)
    titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER

    tabla = documento.add_table(rows=0, cols=2)
    tabla.style = "Light Grid Accent 1"

    for etiqueta, valor in _campos_informe(detalle):
        fila = tabla.add_row().cells
        fila[0].text = etiqueta
        fila[0].paragraphs[0].runs[0].bold = True
        fila[1].text = str(valor)

    for titulo_seccion, campo in [
        ("Descripción", detalle["descripcion"]),
        ("Diagnóstico", detalle["diagnostico"]),
        ("Trabajo realizado", detalle["trabajo_realizado"]),
        ("Observaciones (mejora / cambio sugerido)", detalle["observaciones"]),
    ]:
        documento.add_heading(titulo_seccion, level=2)
        documento.add_paragraph(campo or "—")

    documento.save(ruta_destino)


COLUMNAS_INFORME_PERIODO = [
    ("ID", lambda f: f"#{f['id']}"),
    ("Fecha", lambda f: f["fecha"] or "—"),
    ("Técnico", lambda f: f["tecnico_nombre"] or "—"),
    ("Proyecto", lambda f: f["proyecto_nombre"] or "—"),
    ("Ubicación", lambda f: f["ubicacion_nombre"] or "—"),
    ("Sistema", lambda f: f["sistema_nombre"] or "—"),
    ("Equipo", lambda f: f["equipo_nombre"] or "—"),
    ("Tipo", lambda f: f["tipo_actividad_nombre"] or "—"),
    ("Duración", lambda f: f"{f['duracion_minutos']} min" if f["duracion_minutos"] is not None else "—"),
    ("Caso", lambda f: f["numero_caso"] if f["tiene_caso"] else "Sin caso"),
    ("Resultado", lambda f: f["resultado"] or "—"),
    ("Descripción", lambda f: f["descripcion"] or ""),
]


def exportar_informe_periodo_pdf(filas, resumen, titulo_periodo, ruta_destino):
    """
    Genera un PDF consolidado con el resumen y la tabla de actividades
    de un periodo (informe diario/semanal/mensual/personalizado).
    """
    documento = SimpleDocTemplate(
        ruta_destino, pagesize=landscape(letter),
        topMargin=1.5 * cm, bottomMargin=1.5 * cm, leftMargin=1.5 * cm, rightMargin=1.5 * cm,
    )
    estilos = getSampleStyleSheet()
    estilo_titulo = ParagraphStyle("TituloInforme", parent=estilos["Title"], fontSize=15, spaceAfter=4)
    estilo_subtitulo = ParagraphStyle("Subtitulo", parent=estilos["Normal"], fontSize=10, spaceAfter=10)
    estilo_celda = ParagraphStyle("Celda", parent=estilos["Normal"], fontSize=7, leading=9)

    elementos = []
    elementos.append(Paragraph("TechLog - Informe de Actividades por Periodo", estilo_titulo))
    elementos.append(Paragraph(titulo_periodo, estilo_subtitulo))

    resumen_txt = (
        f"Total actividades: {resumen['total_actividades']}   |   "
        f"Tiempo invertido: {resumen['minutos_totales']} minutos   |   "
        f"Con caso: {resumen['con_caso']}   |   Sin caso: {resumen['sin_caso']}"
    )
    elementos.append(Paragraph(resumen_txt, estilo_subtitulo))
    elementos.append(Spacer(1, 8))

    encabezados = [nombre for nombre, _ in COLUMNAS_INFORME_PERIODO]
    datos = [encabezados]
    for fila in filas:
        datos.append([
            Paragraph(str(extractor(fila)), estilo_celda) for _, extractor in COLUMNAS_INFORME_PERIODO
        ])

    anchos = [1.3, 1.6, 2.2, 2.0, 2.2, 2.2, 1.8, 1.8, 1.6, 1.8, 1.8, 5.5]
    anchos_cm = [a * cm for a in anchos]

    tabla = Table(datos, colWidths=anchos_cm, repeatRows=1)
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6f7")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    elementos.append(tabla)

    documento.build(elementos)


def exportar_informe_periodo_excel(filas, resumen, titulo_periodo, ruta_destino):
    """
    Genera un archivo Excel (.xlsx) con el resumen y la tabla de
    actividades de un periodo.
    """
    libro = Workbook()
    hoja = libro.active
    hoja.title = "Actividades"

    hoja["A1"] = "TechLog - Informe de Actividades por Periodo"
    hoja["A1"].font = Font(bold=True, size=14)
    hoja["A2"] = titulo_periodo
    hoja["A3"] = (
        f"Total actividades: {resumen['total_actividades']}   "
        f"Tiempo invertido: {resumen['minutos_totales']} minutos   "
        f"Con caso: {resumen['con_caso']}   Sin caso: {resumen['sin_caso']}"
    )

    fila_encabezado = 5
    encabezados = [nombre for nombre, _ in COLUMNAS_INFORME_PERIODO]

    for col, nombre in enumerate(encabezados, start=1):
        celda = hoja.cell(row=fila_encabezado, column=col, value=nombre)
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill(start_color="2C3E50", end_color="2C3E50", fill_type="solid")
        celda.alignment = Alignment(horizontal="center")

    for indice_fila, fila in enumerate(filas, start=fila_encabezado + 1):
        for col, (_, extractor) in enumerate(COLUMNAS_INFORME_PERIODO, start=1):
            hoja.cell(row=indice_fila, column=col, value=str(extractor(fila)))

    anchos = [8, 12, 18, 16, 18, 16, 14, 14, 10, 12, 14, 45]
    for col, ancho in enumerate(anchos, start=1):
        hoja.column_dimensions[hoja.cell(row=fila_encabezado, column=col).column_letter].width = ancho

    libro.save(ruta_destino)


def exportar_informe_periodo_csv(filas, ruta_destino):
    """
    Genera un archivo CSV plano con las actividades de un periodo,
    listo para abrir en Excel o cualquier hoja de cálculo.
    """
    encabezados = [nombre for nombre, _ in COLUMNAS_INFORME_PERIODO]

    with open(ruta_destino, "w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(encabezados)

        for fila in filas:
            escritor.writerow([str(extractor(fila)) for _, extractor in COLUMNAS_INFORME_PERIODO])
