from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from App.Modulo_Cursos.config.database import get_db
from App.Modulo_Cursos.controllers.iot_controller import registrar_evento
from App.Modulo_Cursos.deps import require_iot_api_key
from App.Modulo_Cursos.schemas.iot_schema import EventoIotCreate

router = APIRouter(
    prefix="/api/iot",
    tags=["IoT"],
    dependencies=[Depends(require_iot_api_key)],
)


@router.post("/eventos")
def recibir_evento(data: EventoIotCreate, db: Session = Depends(get_db)):
    return registrar_evento(db, data)
