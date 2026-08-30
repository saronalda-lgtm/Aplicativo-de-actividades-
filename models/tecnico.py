class Tecnico:
    """
    Representa a un técnico que registra actividades en el sistema.
    """

    def __init__(self, id=None, nombre="", identificacion="", cargo="", activo=1):
        self.id = id
        self.nombre = nombre
        self.identificacion = identificacion
        self.cargo = cargo
        self.activo = activo

    @staticmethod
    def desde_fila(fila):
        return Tecnico(
            id=fila["id"],
            nombre=fila["nombre"],
            identificacion=fila["identificacion"],
            cargo=fila["cargo"],
            activo=fila["activo"],
        )

    def __str__(self):
        estado = "Activo" if self.activo else "Inactivo"
        cargo_txt = f" - {self.cargo}" if self.cargo else ""
        return f"[{self.id}] {self.nombre}{cargo_txt} ({estado})"
