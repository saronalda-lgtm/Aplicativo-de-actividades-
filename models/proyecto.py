class Proyecto:
    """
    Representa un proyecto dentro de TechLog (ej: MROH, Avinaca, H6, Hanagr).
    """

    def __init__(self, id=None, nombre="", descripcion="", activo=1, fecha_creacion=None):
        self.id = id
        self.nombre = nombre
        self.descripcion = descripcion
        self.activo = activo
        self.fecha_creacion = fecha_creacion

    @staticmethod
    def desde_fila(fila):
        """
        Convierte una fila de la base de datos (sqlite3.Row) en un objeto Proyecto.
        """
        return Proyecto(
            id=fila["id"],
            nombre=fila["nombre"],
            descripcion=fila["descripcion"],
            activo=fila["activo"],
            fecha_creacion=fila["fecha_creacion"],
        )

    def __str__(self):
        estado = "Activo" if self.activo else "Inactivo"
        return f"[{self.id}] {self.nombre} ({estado})"
