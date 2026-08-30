class Actividad:
    """
    Representa una actividad técnica registrada: el corazón de TechLog.
    """

    def __init__(self, id=None, tecnico_id=None, proyecto_id=None, ubicacion_id=None,
                 sistema_id=None, equipo_id=None, tipo_actividad_id=None,
                 fecha="", hora_inicio="", hora_fin="", duracion_minutos=None,
                 tiene_caso=0, numero_caso="",
                 descripcion="", diagnostico="", trabajo_realizado="",
                 resultado="", observaciones="", codigo_grupo="", punto_intervenido=""):
        self.id = id
        self.tecnico_id = tecnico_id
        self.proyecto_id = proyecto_id
        self.ubicacion_id = ubicacion_id
        self.sistema_id = sistema_id
        self.equipo_id = equipo_id
        self.tipo_actividad_id = tipo_actividad_id
        self.fecha = fecha
        self.hora_inicio = hora_inicio
        self.hora_fin = hora_fin
        self.duracion_minutos = duracion_minutos
        self.tiene_caso = tiene_caso
        self.numero_caso = numero_caso
        self.descripcion = descripcion
        self.diagnostico = diagnostico
        self.trabajo_realizado = trabajo_realizado
        self.resultado = resultado
        self.observaciones = observaciones
        self.codigo_grupo = codigo_grupo
        self.punto_intervenido = punto_intervenido

    @staticmethod
    def desde_fila(fila):
        return Actividad(
            id=fila["id"],
            tecnico_id=fila["tecnico_id"],
            proyecto_id=fila["proyecto_id"],
            ubicacion_id=fila["ubicacion_id"],
            sistema_id=fila["sistema_id"],
            equipo_id=fila["equipo_id"],
            tipo_actividad_id=fila["tipo_actividad_id"],
            fecha=fila["fecha"],
            hora_inicio=fila["hora_inicio"],
            hora_fin=fila["hora_fin"],
            duracion_minutos=fila["duracion_minutos"],
            tiene_caso=fila["tiene_caso"],
            numero_caso=fila["numero_caso"],
            descripcion=fila["descripcion"],
            diagnostico=fila["diagnostico"],
            trabajo_realizado=fila["trabajo_realizado"],
            resultado=fila["resultado"],
            observaciones=fila["observaciones"],
            codigo_grupo=fila["codigo_grupo"] if "codigo_grupo" in fila.keys() else "",
            punto_intervenido=fila["punto_intervenido"] if "punto_intervenido" in fila.keys() else "",
        )
