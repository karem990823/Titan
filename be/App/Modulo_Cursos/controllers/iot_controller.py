from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from App.Modulo_Cursos.models.accidente_model import Accidente
from App.Modulo_Cursos.models.tipo_accidente_model import TipoAccidente
from App.Modulo_Cursos.models.usuario_model import Usuario
from App.Modulo_Cursos.schemas.iot_schema import EventoIotCreate
from App.Modulo_Cursos.utils.response import api_response

NOMBRE_TIPO_CAIDA = "Caída detectada por sensor IoT"
NOMBRE_TIPO_DESCONEXION = "Desconexión de arnés detectada por sensor IoT"

# Solo estos eventos abren un incidente automáticamente; "lectura_normal" solo se confirma.
TIPOS_ACCIDENTE_POR_EVENTO = {
    "caida_detectada": NOMBRE_TIPO_CAIDA,
    "desconexion_arnes": NOMBRE_TIPO_DESCONEXION,
}


def _validar_trabajador_existe(db: Session, id_trabajador: int) -> None:
    if not db.query(Usuario).filter(Usuario.id_usuario == id_trabajador).first():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=api_response(
                success=False,
                message="No se pudo procesar el evento",
                error="El trabajador indicado no existe"
            )
        )


def _obtener_o_crear_tipo_accidente(db: Session, nombre: str) -> TipoAccidente:
    tipo = db.query(TipoAccidente).filter(TipoAccidente.nombre == nombre).first()
    if not tipo:
        tipo = TipoAccidente(nombre=nombre)
        db.add(tipo)
        db.commit()
        db.refresh(tipo)
    return tipo


def registrar_evento(db: Session, data: EventoIotCreate) -> dict:
    _validar_trabajador_existe(db, data.id_trabajador)

    nombre_tipo = TIPOS_ACCIDENTE_POR_EVENTO.get(data.tipo_evento)
    if not nombre_tipo:
        return api_response(
            success=True,
            message="Lectura registrada, sin anomalías",
            data={"incidente_creado": False}
        )

    tipo = _obtener_o_crear_tipo_accidente(db, nombre_tipo)
    accidente = Accidente(
        fecha=date.today(),
        lugar=f"Reportado por el dispositivo '{data.dispositivo}'",
        id_trabajador=data.id_trabajador,
        id_tipo_accidente=tipo.id_tipo_accidente,
        descripcion=f"Evento '{data.tipo_evento}' generado automáticamente (valor reportado: {data.valor}).",
        estado="abierto",
    )
    db.add(accidente)
    db.commit()
    db.refresh(accidente)

    return api_response(
        success=True,
        message="Incidente generado automáticamente a partir del evento del sensor",
        data={"incidente_creado": True, "id_accidente": accidente.id_accidente}
    )
