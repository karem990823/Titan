from App.Modulo_Cursos.config.config import settings
from App.Modulo_Cursos.models.accidente_model import Accidente
from tests.helpers import crear_trabajador_apto


def _headers(api_key: str = settings.IOT_API_KEY) -> dict:
    return {"X-IoT-Key": api_key}


def _evento(id_trabajador: int, tipo_evento: str, valor: float = 0.4) -> dict:
    return {
        "id_trabajador": id_trabajador,
        "dispositivo": "arnes-sensor-01",
        "tipo_evento": tipo_evento,
        "valor": valor,
    }


def test_lectura_normal_no_genera_incidente(client, db_session, roles, tipo_cc, empresa_a):
    trabajador = crear_trabajador_apto(db_session, roles, empresa_a, tipo_cc, numero=5001)

    res = client.post("/api/iot/eventos", json=_evento(trabajador.id_usuario, "lectura_normal"), headers=_headers())

    assert res.status_code == 200
    assert res.json()["data"]["incidente_creado"] is False
    assert db_session.query(Accidente).count() == 0


def test_caida_detectada_crea_incidente_abierto(client, db_session, roles, tipo_cc, empresa_a):
    trabajador = crear_trabajador_apto(db_session, roles, empresa_a, tipo_cc, numero=5002)

    res = client.post(
        "/api/iot/eventos", json=_evento(trabajador.id_usuario, "caida_detectada", valor=7.8), headers=_headers()
    )

    assert res.status_code == 200
    assert res.json()["data"]["incidente_creado"] is True

    accidente = db_session.query(Accidente).one()
    assert accidente.estado == "abierto"
    assert accidente.id_trabajador == trabajador.id_usuario


def test_desconexion_arnes_crea_incidente(client, db_session, roles, tipo_cc, empresa_a):
    trabajador = crear_trabajador_apto(db_session, roles, empresa_a, tipo_cc, numero=5003)

    res = client.post(
        "/api/iot/eventos", json=_evento(trabajador.id_usuario, "desconexion_arnes"), headers=_headers()
    )

    assert res.status_code == 200
    assert db_session.query(Accidente).count() == 1


def test_trabajador_inexistente_responde_404(client):
    res = client.post("/api/iot/eventos", json=_evento(999999, "lectura_normal"), headers=_headers())

    assert res.status_code == 404


def test_sin_api_key_responde_401(client, db_session, roles, tipo_cc, empresa_a):
    trabajador = crear_trabajador_apto(db_session, roles, empresa_a, tipo_cc, numero=5004)

    res = client.post("/api/iot/eventos", json=_evento(trabajador.id_usuario, "lectura_normal"))

    assert res.status_code == 401


def test_api_key_incorrecta_responde_401(client, db_session, roles, tipo_cc, empresa_a):
    trabajador = crear_trabajador_apto(db_session, roles, empresa_a, tipo_cc, numero=5005)

    res = client.post(
        "/api/iot/eventos", json=_evento(trabajador.id_usuario, "lectura_normal"), headers=_headers("clave-incorrecta")
    )

    assert res.status_code == 401
