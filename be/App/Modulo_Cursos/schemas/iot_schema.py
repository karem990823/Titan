from typing import Literal, Optional

from pydantic import BaseModel, Field

TipoEventoIot = Literal["lectura_normal", "caida_detectada", "desconexion_arnes"]


class EventoIotCreate(BaseModel):
    id_trabajador: int
    dispositivo: str = Field(min_length=1, max_length=50)
    tipo_evento: TipoEventoIot
    valor: Optional[float] = None
