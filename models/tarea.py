class Tarea:
    """
    Representa una tarea programada a futuro (agenda de trabajo).
    """

    def __init__(self, id=None, fecha="", titulo="", descripcion="",
                 proyecto_id=None, tecnico_id=None, completada=0):
        self.id = id
        self.fecha = fecha
        self.titulo = titulo
        self.descripcion = descripcion
        self.proyecto_id = proyecto_id
        self.tecnico_id = tecnico_id
        self.completada = completada

    @staticmethod
    def desde_fila(fila):
        return Tarea(
            id=fila["id"],
            fecha=fila["fecha"],
            titulo=fila["titulo"],
            descripcion=fila["descripcion"],
            proyecto_id=fila["proyecto_id"],
            tecnico_id=fila["tecnico_id"],
            completada=fila["completada"],
        )
