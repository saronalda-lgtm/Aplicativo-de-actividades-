TechLog Web — versión móvil para registrar actividades y ver el
historial reciente desde el navegador del celular.

Reutiliza exactamente la misma capa de servicios (services/) que usa
el programa de escritorio, y se conecta a la MISMA base de datos en
la nube — así los datos quedan sincronizados en tiempo real entre el
celular y la PC.
"""

import sys
import os
import secrets
from pathlib import Path
from datetime import datetime

# Permite importar services/, models/, database/ desde la carpeta
# raíz de TechLog (un nivel arriba de webapp/), sin importar desde
# dónde se ejecute este archivo.
RAIZ_PROYECTO = str(Path(__file__).resolve().parent.parent)
if RAIZ_PROYECTO not in sys.path:
    sys.path.insert(0, RAIZ_PROYECTO)

from flask import Flask, render_template, request, redirect, url_for, session, flash

from database.schema import crear_tablas
from services import (
    usuario_service, tecnico_service, proyecto_service, ubicacion_service,
    sistema_service, equipo_service, tipo_actividad_service, resultado_service,
    actividad_service,
)


app = Flask(__name__)

_clave_entorno = os.environ.get("TECHLOG_SECRET_KEY")
if _clave_entorno:
    app.secret_key = _clave_entorno
else:
    # Sin variable de entorno configurada: se genera una clave aleatoria
    # nueva en cada arranque (en vez de usar un texto fijo y adivinable).
    # Esto es más seguro, pero invalida las sesiones activas al reiniciar
    # el servidor — configura TECHLOG_SECRET_KEY en producción para evitarlo.
    app.secret_key = secrets.token_hex(32)
    print("⚠️  AVISO DE SEGURIDAD: no se configuró TECHLOG_SECRET_KEY. "
          "Se generó una clave temporal aleatoria para esta ejecución. "
          "Configura la variable de entorno TECHLOG_SECRET_KEY en producción.")

crear_tablas()


def usuario_autenticado():
    return session.get("usuario_id") is not None


def nombre_para_auditoria():
    return session.get("nombre_completo") or session.get("nombre_usuario") or "desconocido"


@app.before_request
def requerir_login():
    rutas_publicas = {"login", "static"}
    if request.endpoint not in rutas_publicas and not usuario_autenticado():
        return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        nombre_usuario = request.form.get("usuario", "").strip()
        contraseña = request.form.get("contraseña", "")

        usuario = usuario_service.verificar_credenciales(nombre_usuario, contraseña)

        if usuario is None:
            flash("Usuario o contraseña incorrectos.")
            return render_template("login.html")

        session["usuario_id"] = usuario["id"]
        session["nombre_usuario"] = usuario["nombre_usuario"]
        session["nombre_completo"] = usuario["nombre_completo"]
        session["rol"] = usuario["rol"]
        session["tecnico_id"] = usuario["tecnico_id"]

        return redirect(url_for("nueva_actividad"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/", methods=["GET", "POST"])
@app.route("/nueva-actividad", methods=["GET", "POST"])
def nueva_actividad():
    tecnicos = tecnico_service.listar_tecnicos()
    proyectos = proyecto_service.listar_proyectos()
    sistemas = sistema_service.listar_sistemas()
    tipos = tipo_actividad_service.listar_tipos_actividad()
    resultados = resultado_service.listar_resultados()

    proyecto_id_seleccionado = request.values.get("proyecto_id", type=int)
    if proyecto_id_seleccionado is None and proyectos:
        proyecto_id_seleccionado = proyectos[0].id

    ubicaciones = ubicacion_service.listar_ubicaciones(proyecto_id_seleccionado) if proyecto_id_seleccionado else []
    ubicacion_id_seleccionada = request.values.get("ubicacion_id", type=int)

    equipos = equipo_service.listar_equipos(
        proyecto_id_seleccionado, ubicacion_id=ubicacion_id_seleccionada
    ) if proyecto_id_seleccionado else []

    if request.method == "POST":
        try:
            tecnico_id = int(request.form["tecnico_id"])
            proyecto_id = int(request.form["proyecto_id"])
            sistema_id = int(request.form["sistema_id"])
            tipo_actividad_id = int(request.form["tipo_actividad_id"])
            descripcion = request.form.get("descripcion", "")

            ubicacion_id = request.form.get("ubicacion_id") or None
            ubicacion_id = int(ubicacion_id) if ubicacion_id else None

            equipo_id = request.form.get("equipo_id") or None
            equipo_id = int(equipo_id) if equipo_id else None

            resultado_id = request.form.get("resultado_id") or None
            resultado_texto = ""
            if resultado_id:
                resultado_obj = next((r for r in resultados if r.id == int(resultado_id)), None)
                resultado_texto = resultado_obj.nombre if resultado_obj else ""

            tiene_caso = request.form.get("tiene_caso") == "on"

            nuevo_id = actividad_service.crear_actividad(
                tecnico_id=tecnico_id,
                proyecto_id=proyecto_id,
                sistema_id=sistema_id,
                tipo_actividad_id=tipo_actividad_id,
                descripcion=descripcion,
                fecha=request.form.get("fecha") or None,
                ubicacion_id=ubicacion_id,
                equipo_id=equipo_id,
                hora_inicio=request.form.get("hora_inicio", ""),
                hora_fin=request.form.get("hora_fin", ""),
                tiene_caso=tiene_caso,
                numero_caso=request.form.get("numero_caso", ""),
                punto_intervenido=request.form.get("punto_intervenido", ""),
                codigo_grupo=request.form.get("codigo_grupo", ""),
                resultado=resultado_texto,
                observaciones=request.form.get("observaciones", ""),
                usuario=nombre_para_auditoria(),
            )

            flash(f"✔ Actividad #{nuevo_id} guardada correctamente.")
            return redirect(url_for("nueva_actividad"))

        except ValueError as error:
            flash(f"Error: {error}")

    return render_template(
        "nueva_actividad.html",
        tecnicos=tecnicos, proyectos=proyectos, ubicaciones=ubicaciones,
        sistemas=sistemas, equipos=equipos, tipos=tipos, resultados=resultados,
        proyecto_id_seleccionado=proyecto_id_seleccionado,
        ubicacion_id_seleccionada=ubicacion_id_seleccionada,
        fecha_hoy=datetime.now().strftime("%Y-%m-%d"),
        tecnico_id_sesion=session.get("tecnico_id"),
    )


@app.route("/historial")
def historial():
    filas = actividad_service.listar_actividades(limite=50)
    return render_template("historial.html", filas=filas)
