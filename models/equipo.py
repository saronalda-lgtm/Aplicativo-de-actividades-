class Equipo:
    """
    Representa un equipo físico dentro de un proyecto, ubicación y sistema
    (ej: Molinete, cámara, NVR, switch).
    """

    def __init__(self, id=None, sistema_id=None, proyecto_id=None, ubicacion_id=None,
                 nombre="", marca="", modelo="", serial="", descripcion="", activo=1, referencia=""):
        self.id = id
        self.sistema_id = sistema_id
        self.proyecto_id = proyecto_id
        self.ubicacion_id = ubicacion_id
        self.nombre = nombre
        self.marca = marca
        self.modelo = modelo
        self.serial = serial
        self.descripcion = descripcion
        self.activo = activo
        self.referencia = referencia

    @staticmethod
    def desde_fila(fila):
        return Equipo(
            id=fila["id"],
            sistema_id=fila["sistema_id"],
            proyecto_id=fila["proyecto_id"],
            ubicacion_id=fila["ubicacion_id"],
            nombre=fila["nombre"],
            marca=fila["marca"],
            modelo=fila["modelo"],
            serial=fila["serial"],
            descripcion=fila["descripcion"],
            activo=fila["activo"],
            referencia=fila["referencia"] if "referencia" in fila.keys() else "",
        )

    def __str__(self):
        estado = "Activo" if self.activo else "Inactivo"
        detalle = " ".join(
            parte for parte in [self.marca, self.modelo] if parte
        )
        detalle_txt = f" - {detalle}" if detalle else ""
        referencia_txt = f" ({self.referencia})" if self.referencia else ""
        return f"[{self.id}] {self.nombre}{referencia_txt}{detalle_txt} ({estado})"
