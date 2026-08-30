class Ubicacion:
    """
    Representa una ubicación dentro de un proyecto
    (ej: Acceso principal, Cuarto de control, Parqueadero).
    """

    def __init__(self, id=None, proyecto_id=None, nombre="", descripcion="", activo=1):
        self.id = id
        self.proyecto_id = proyecto_id
        self.nombre = nombre
        self.descripcion = descripcion
        self.activo = activo

    @staticmethod
    def desde_fila(fila):
        """
        Convierte una fila de la base de datos (sqlite3.Row) en un objeto Ubicacion.
        """
        return Ubicacion(
            id=fila["id"],
            proyecto_id=fila["proyecto_id"],
            nombre=fila["nombre"],
            descripcion=fila["descripcion"],
            activo=fila["activo"],
        )

    def __str__(self):
        estado = "Activo" if self.activo else "Inactivo"
        return f"[{self.id}] {self.nombre} ({estado})"
