class Resultado:
    """
    Representa un resultado posible de una actividad
    (ej: Operativo, Pendiente, Escalado, En prueba).
    """

    def __init__(self, id=None, nombre="", descripcion="", activo=1):
        self.id = id
        self.nombre = nombre
        self.descripcion = descripcion
        self.activo = activo

    @staticmethod
    def desde_fila(fila):
        return Resultado(
            id=fila["id"],
            nombre=fila["nombre"],
            descripcion=fila["descripcion"],
            activo=fila["activo"],
        )

    def __str__(self):
        estado = "Activo" if self.activo else "Inactivo"
        return f"[{self.id}] {self.nombre} ({estado})"
