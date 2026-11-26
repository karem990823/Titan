from pydantic import BaseModel, Field, field_validator
from datetime import date, time

class ProgramacionBase(BaseModel):
    id_curso: int
    fecha: date
    hora: time
    cupos: int = Field(gt=0)
    id_usuario: int

    @field_validator("fecha")
    @classmethod
    def fecha_no_puede_ser_pasada(cls, valor: date) -> date:
        if valor < date.today():
            raise ValueError("La fecha de la programación no puede ser anterior a hoy")
        return valor

class ProgramacionResponse(ProgramacionBase):
    id_programacion: int

    class Config:
        from_attributes = True