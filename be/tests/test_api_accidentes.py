from datetime import date

import pytest

from App.Modulo_Cursos.models.accidente_model import Accidente
from App.Modulo_Cursos.models.historial_estado_incidente_model import HistorialEstadoIncidente
from App.Modulo_Cursos.models.tipo_accidente_model import TipoAccidente
from App.Modulo_Cursos.models.usuario_model import Usuario
from App.Modulo_Cursos.utils.security import hash_password


def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def tipo_accidente(db_session):
    t = TipoAccidente(nombre="Caída de altura")
    db_session.add(t)
    db_session.commit()
    db_session.refresh(t)
    return t


@pytest.fixture()
def trabajador(db_session, roles):
    u = Usuario(
        tipo_registro="trabajador", nombre="Pedro", apellido="Lopez",
        correo="pedro.lopez@test.com", password_hash=hash_password("123"),
        id_rol=roles["Participante"].id_rol, estado_activo=True,
    )
    db_session.add(u)
    db_session.commit()
    db_session.refresh(u)
    return u


def _payload(trabajador_obj, tipo_obj, **extra):
    base = {
        "fecha": "2026-01-15",
        "lugar": "Torre de entrenamiento",
        "id_trabajador": trabajador_obj.id_usuario,
        "id_tipo_accidente": tipo_obj.id_tipo_accidente,
        "descripcion": "Caída desde 2 metros",
    }
    base.update(extra)
    return base


def test_crear_accidente_caso_feliz(client, instructor_token, trabajador, tipo_accidente, db_session):
    res = client.post("/api/accidentes/", json=_payload(trabajador, tipo_accidente), headers=_headers(instructor_token))

    assert res.status_code == 200
    cuerpo = res.json()
    assert cuerpo["success"] is True

    creado = db_session.query(Accidente).filter(Accidente.id_accidente == cuerpo["data"]["id_accidente"]).first()
    assert creado.estado == "abierto"
    assert creado.lugar == "Torre de entrenamiento"


def test_crear_accidente_trabajador_inexistente_responde_404(client, instructor_token, tipo_accidente):
    res = client.post("/api/accidentes/", json={
        "fecha": "2026-01-15", "lugar": "X", "id_trabajador": 999999,
        "id_tipo_accidente": tipo_accidente.id_tipo_accidente,
    }, headers=_headers(instructor_token))

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "El trabajador indicado no existe"


def test_crear_accidente_tipo_inexistente_responde_404(client, instructor_token, trabajador):
    res = client.post("/api/accidentes/", json={
        "fecha": "2026-01-15", "lugar": "X", "id_trabajador": trabajador.id_usuario,
        "id_tipo_accidente": 999999,
    }, headers=_headers(instructor_token))

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "El tipo de incidente indicado no existe"


def test_listar_accidentes_incluye_nombre_de_trabajador_y_tipo(client, db_session, instructor_token, trabajador, tipo_accidente):
    db_session.add(Accidente(
        fecha=date(2026, 1, 10), lugar="Zona A", id_trabajador=trabajador.id_usuario,
        id_tipo_accidente=tipo_accidente.id_tipo_accidente, descripcion="desc",
    ))
    db_session.commit()

    res = client.get("/api/accidentes/", headers=_headers(instructor_token))

    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) == 1
    assert data[0]["trabajador"] == "Pedro Lopez"
    assert data[0]["tipo_accidente"] == "Caída de altura"
    assert data[0]["estado"] == "abierto"


def test_listar_accidentes_por_trabajador_filtra_solo_los_suyos(client, db_session, instructor_token, trabajador, tipo_accidente, roles):
    otro = Usuario(
        tipo_registro="trabajador", nombre="Otro", apellido="Trabajador",
        correo="otro@test.com", password_hash=hash_password("123"),
        id_rol=roles["Participante"].id_rol, estado_activo=True,
    )
    db_session.add(otro)
    db_session.commit()
    db_session.refresh(otro)

    db_session.add_all([
        Accidente(fecha=date(2026, 1, 10), lugar="A", id_trabajador=trabajador.id_usuario, id_tipo_accidente=tipo_accidente.id_tipo_accidente),
        Accidente(fecha=date(2026, 1, 11), lugar="B", id_trabajador=otro.id_usuario, id_tipo_accidente=tipo_accidente.id_tipo_accidente),
    ])
    db_session.commit()

    res = client.get(f"/api/accidentes/trabajador/{trabajador.id_usuario}", headers=_headers(instructor_token))

    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) == 1
    assert data[0]["lugar"] == "A"


def test_listar_accidentes_por_trabajador_inexistente_responde_404(client, instructor_token):
    res = client.get("/api/accidentes/trabajador/999999", headers=_headers(instructor_token))

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "El trabajador indicado no existe"


def test_actualizar_accidente_caso_feliz(client, db_session, instructor_token, trabajador, tipo_accidente):
    accidente = Accidente(
        fecha=date(2026, 1, 10), lugar="Zona vieja", id_trabajador=trabajador.id_usuario,
        id_tipo_accidente=tipo_accidente.id_tipo_accidente,
    )
    db_session.add(accidente)
    db_session.commit()
    db_session.refresh(accidente)

    res = client.put(
        f"/api/accidentes/{accidente.id_accidente}",
        json={"lugar": "Zona nueva"},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 200
    db_session.refresh(accidente)
    assert accidente.lugar == "Zona nueva"


def test_actualizar_accidente_inexistente_responde_404(client, instructor_token):
    res = client.put("/api/accidentes/999999", json={"lugar": "X"}, headers=_headers(instructor_token))

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "No existe un incidente con ese ID"


def test_actualizar_accidente_con_trabajador_nuevo_inexistente_responde_404(client, db_session, instructor_token, trabajador, tipo_accidente):
    accidente = Accidente(
        fecha=date(2026, 1, 10), lugar="Zona", id_trabajador=trabajador.id_usuario,
        id_tipo_accidente=tipo_accidente.id_tipo_accidente,
    )
    db_session.add(accidente)
    db_session.commit()
    db_session.refresh(accidente)

    res = client.put(
        f"/api/accidentes/{accidente.id_accidente}",
        json={"id_trabajador": 999999},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "El trabajador indicado no existe"


def test_eliminar_accidente_caso_feliz(client, db_session, instructor_token, trabajador, tipo_accidente):
    accidente = Accidente(
        fecha=date(2026, 1, 10), lugar="Zona", id_trabajador=trabajador.id_usuario,
        id_tipo_accidente=tipo_accidente.id_tipo_accidente,
    )
    db_session.add(accidente)
    db_session.commit()
    db_session.refresh(accidente)
    id_accidente = accidente.id_accidente

    res = client.delete(f"/api/accidentes/{id_accidente}", headers=_headers(instructor_token))

    assert res.status_code == 200
    assert db_session.query(Accidente).filter(Accidente.id_accidente == id_accidente).first() is None


def test_eliminar_accidente_inexistente_responde_404(client, instructor_token):
    res = client.delete("/api/accidentes/999999", headers=_headers(instructor_token))

    assert res.status_code == 404


def test_listar_tipos_accidente(client, instructor_token, tipo_accidente):
    res = client.get("/api/tipos-accidente/", headers=_headers(instructor_token))

    assert res.status_code == 200
    data = res.json()
    assert {"id_tipo_accidente": tipo_accidente.id_tipo_accidente, "nombre": "Caída de altura"} in data


def test_cambiar_estado_abierto_a_en_seguimiento_instructor_puede(client, db_session, instructor_token, trabajador, tipo_accidente):
    accidente = Accidente(
        fecha=date(2026, 1, 10), lugar="Zona", id_trabajador=trabajador.id_usuario,
        id_tipo_accidente=tipo_accidente.id_tipo_accidente, estado="abierto",
    )
    db_session.add(accidente)
    db_session.commit()
    db_session.refresh(accidente)

    res = client.patch(
        f"/api/accidentes/{accidente.id_accidente}/estado",
        json={"nuevo_estado": "en_seguimiento"},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 200
    assert res.json()["data"]["estado"] == "en_seguimiento"
    db_session.refresh(accidente)
    assert accidente.estado == "en_seguimiento"

    historial = db_session.query(HistorialEstadoIncidente).filter(
        HistorialEstadoIncidente.id_accidente == accidente.id_accidente
    ).first()
    assert historial.estado_anterior == "abierto"
    assert historial.estado_nuevo == "en_seguimiento"


def test_cambiar_estado_no_puede_saltar_de_abierto_a_cerrado(client, db_session, instructor_token, trabajador, tipo_accidente):
    # Mutación verificada: agregar "cerrado" a TRANSICIONES_VALIDAS["abierto"] hace fallar esta prueba.
    accidente = Accidente(
        fecha=date(2026, 1, 10), lugar="Zona", id_trabajador=trabajador.id_usuario,
        id_tipo_accidente=tipo_accidente.id_tipo_accidente, estado="abierto",
    )
    db_session.add(accidente)
    db_session.commit()
    db_session.refresh(accidente)

    res = client.patch(
        f"/api/accidentes/{accidente.id_accidente}/estado",
        json={"nuevo_estado": "cerrado"},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 400
    assert "abierto" in res.json()["detail"]["error"]
    assert "cerrado" in res.json()["detail"]["error"]


def test_cambiar_estado_no_puede_retroceder_de_en_seguimiento_a_abierto(client, db_session, instructor_token, trabajador, tipo_accidente):
    accidente = Accidente(
        fecha=date(2026, 1, 10), lugar="Zona", id_trabajador=trabajador.id_usuario,
        id_tipo_accidente=tipo_accidente.id_tipo_accidente, estado="en_seguimiento",
    )
    db_session.add(accidente)
    db_session.commit()
    db_session.refresh(accidente)

    res = client.patch(
        f"/api/accidentes/{accidente.id_accidente}/estado",
        json={"nuevo_estado": "abierto"},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 400


def test_cambiar_estado_a_cerrado_requiere_administrador(client, db_session, instructor_token, trabajador, tipo_accidente):
    accidente = Accidente(
        fecha=date(2026, 1, 10), lugar="Zona", id_trabajador=trabajador.id_usuario,
        id_tipo_accidente=tipo_accidente.id_tipo_accidente, estado="en_seguimiento",
    )
    db_session.add(accidente)
    db_session.commit()
    db_session.refresh(accidente)

    # Un Instructor no puede cerrar el incidente
    res = client.patch(
        f"/api/accidentes/{accidente.id_accidente}/estado",
        json={"nuevo_estado": "cerrado"},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 403
    assert res.json()["detail"]["error"] == "Solo un Administrador puede cerrar un incidente"
    db_session.refresh(accidente)
    assert accidente.estado == "en_seguimiento"  # no cambió


def test_cambiar_estado_a_cerrado_un_administrador_si_puede(client, db_session, admin_token, trabajador, tipo_accidente):
    accidente = Accidente(
        fecha=date(2026, 1, 10), lugar="Zona", id_trabajador=trabajador.id_usuario,
        id_tipo_accidente=tipo_accidente.id_tipo_accidente, estado="en_seguimiento",
    )
    db_session.add(accidente)
    db_session.commit()
    db_session.refresh(accidente)

    res = client.patch(
        f"/api/accidentes/{accidente.id_accidente}/estado",
        json={"nuevo_estado": "cerrado"},
        headers=_headers(admin_token),
    )

    assert res.status_code == 200
    db_session.refresh(accidente)
    assert accidente.estado == "cerrado"


def test_cambiar_estado_de_incidente_inexistente_responde_404(client, instructor_token):
    res = client.patch(
        "/api/accidentes/999999/estado",
        json={"nuevo_estado": "en_seguimiento"},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 404


def test_listar_historial_estado_ordenado_por_fecha(client, db_session, instructor_token, admin_token, trabajador, tipo_accidente):
    accidente = Accidente(
        fecha=date(2026, 1, 10), lugar="Zona", id_trabajador=trabajador.id_usuario,
        id_tipo_accidente=tipo_accidente.id_tipo_accidente, estado="abierto",
    )
    db_session.add(accidente)
    db_session.commit()
    db_session.refresh(accidente)

    client.patch(
        f"/api/accidentes/{accidente.id_accidente}/estado",
        json={"nuevo_estado": "en_seguimiento"},
        headers=_headers(instructor_token),
    )
    client.patch(
        f"/api/accidentes/{accidente.id_accidente}/estado",
        json={"nuevo_estado": "cerrado"},
        headers=_headers(admin_token),
    )

    res = client.get(f"/api/accidentes/{accidente.id_accidente}/historial", headers=_headers(instructor_token))

    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) == 2
    assert data[0]["estado_nuevo"] == "en_seguimiento"
    assert data[1]["estado_nuevo"] == "cerrado"


def test_listar_historial_de_incidente_inexistente_responde_404(client, instructor_token):
    res = client.get("/api/accidentes/999999/historial", headers=_headers(instructor_token))

    assert res.status_code == 404
