from datetime import date, timedelta

import pytest

from App.Modulo_Cursos.models.certificado_indumentaria_model import CertificadoIndumentaria
from App.Modulo_Cursos.models.indumentaria_model import Indumentaria
from App.Modulo_Cursos.models.inspeccion_indumentaria_model import InspeccionIndumentaria


def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def indumentaria(db_session):
    i = Indumentaria(nombre="Arnés de cuerpo completo", descripcion="Marca X")
    db_session.add(i)
    db_session.commit()
    db_session.refresh(i)
    return i


def _inspeccionar(db_session, indumentaria_obj, inspector, resultado="apto", fecha=None):
    insp = InspeccionIndumentaria(
        fecha=fecha or date.today(), id_indumentaria=indumentaria_obj.id_indumentaria,
        id_usuario=inspector.id_usuario, resultado=resultado,
    )
    db_session.add(insp)
    db_session.commit()
    db_session.refresh(insp)
    return insp


def test_crear_certificado_caso_feliz(client, admin_token, indumentaria):
    res = client.post(
        "/api/certificados-indumentaria/",
        json={
            "id_indumentaria": indumentaria.id_indumentaria,
            "fecha_emision": "2026-01-01",
            "fecha_vencimiento": "2027-01-01",
            "estado": "apto",
        },
        headers=_headers(admin_token),
    )

    assert res.status_code == 200
    assert res.json()["success"] is True


def test_crear_certificado_con_indumentaria_inexistente_responde_404(client, admin_token):
    res = client.post(
        "/api/certificados-indumentaria/",
        json={"id_indumentaria": 999999, "fecha_emision": "2026-01-01", "fecha_vencimiento": "2027-01-01", "estado": "apto"},
        headers=_headers(admin_token),
    )

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "La indumentaria indicada no existe"


def test_crear_certificado_con_vencimiento_anterior_a_emision_responde_400(client, admin_token, indumentaria):
    res = client.post(
        "/api/certificados-indumentaria/",
        json={
            "id_indumentaria": indumentaria.id_indumentaria,
            "fecha_emision": "2026-06-01",
            "fecha_vencimiento": "2026-01-01",
            "estado": "apto",
        },
        headers=_headers(admin_token),
    )

    assert res.status_code == 400
    assert res.json()["detail"]["error"] == "La fecha de vencimiento no puede ser anterior a la de emisión"


def test_crear_certificado_con_fecha_de_vencimiento_igual_a_la_de_emision_si_se_permite(client, admin_token, indumentaria):
    # Mutación verificada: cambiar "fecha_vencimiento < fecha_emision" por "<=" hace
    # fallar esta prueba (un certificado emitido y vencido el mismo día es un caso límite válido).
    res = client.post(
        "/api/certificados-indumentaria/",
        json={
            "id_indumentaria": indumentaria.id_indumentaria,
            "fecha_emision": "2026-06-01",
            "fecha_vencimiento": "2026-06-01",
            "estado": "apto",
        },
        headers=_headers(admin_token),
    )

    assert res.status_code == 200


def test_obtener_certificado_inexistente_responde_404(client, admin_token):
    res = client.get("/api/certificados-indumentaria/999999", headers=_headers(admin_token))

    assert res.status_code == 404


def test_actualizar_certificado_con_fechas_invalidas_responde_400(client, db_session, admin_token, indumentaria):
    cert = CertificadoIndumentaria(
        id_indumentaria=indumentaria.id_indumentaria,
        fecha_emision=date(2026, 1, 1), fecha_vencimiento=date(2027, 1, 1), estado="apto",
    )
    db_session.add(cert)
    db_session.commit()
    db_session.refresh(cert)

    res = client.put(
        f"/api/certificados-indumentaria/{cert.id_certificado_equipo}",
        json={"fecha_vencimiento": "2025-01-01"},
        headers=_headers(admin_token),
    )

    assert res.status_code == 400


def test_actualizar_certificado_con_indumentaria_nueva_inexistente_responde_404(client, db_session, admin_token, indumentaria):
    cert = CertificadoIndumentaria(
        id_indumentaria=indumentaria.id_indumentaria,
        fecha_emision=date(2026, 1, 1), fecha_vencimiento=date(2027, 1, 1), estado="apto",
    )
    db_session.add(cert)
    db_session.commit()
    db_session.refresh(cert)

    res = client.put(
        f"/api/certificados-indumentaria/{cert.id_certificado_equipo}",
        json={"id_indumentaria": 999999},
        headers=_headers(admin_token),
    )

    assert res.status_code == 404


def test_actualizar_certificado_inexistente_responde_404(client, admin_token):
    res = client.put("/api/certificados-indumentaria/999999", json={"estado": "no_apto"}, headers=_headers(admin_token))

    assert res.status_code == 404


def test_eliminar_certificado_caso_feliz(client, db_session, admin_token, indumentaria):
    cert = CertificadoIndumentaria(
        id_indumentaria=indumentaria.id_indumentaria,
        fecha_emision=date(2026, 1, 1), fecha_vencimiento=date(2027, 1, 1), estado="apto",
    )
    db_session.add(cert)
    db_session.commit()
    db_session.refresh(cert)
    id_cert = cert.id_certificado_equipo

    res = client.delete(f"/api/certificados-indumentaria/{id_cert}", headers=_headers(admin_token))

    assert res.status_code == 200
    assert db_session.query(CertificadoIndumentaria).filter(CertificadoIndumentaria.id_certificado_equipo == id_cert).first() is None


def test_eliminar_certificado_inexistente_responde_404(client, admin_token):
    res = client.delete("/api/certificados-indumentaria/999999", headers=_headers(admin_token))

    assert res.status_code == 404


def test_generar_desde_inspeccion_sin_inspecciones_responde_400(client, admin_token, indumentaria):
    res = client.post(f"/api/certificados-indumentaria/generar/{indumentaria.id_indumentaria}", headers=_headers(admin_token))

    assert res.status_code == 400
    assert res.json()["detail"]["error"] == "El equipo no tiene una inspección vigente con resultado apto"


def test_generar_desde_inspeccion_con_resultado_no_apto_responde_400(client, db_session, admin_token, indumentaria, instructor):
    _inspeccionar(db_session, indumentaria, instructor, resultado="no_apto")

    res = client.post(f"/api/certificados-indumentaria/generar/{indumentaria.id_indumentaria}", headers=_headers(admin_token))

    assert res.status_code == 400


def test_generar_desde_inspeccion_con_indumentaria_inexistente_responde_404(client, admin_token):
    res = client.post("/api/certificados-indumentaria/generar/999999", headers=_headers(admin_token))

    assert res.status_code == 404


def test_generar_desde_inspeccion_apta_crea_certificado_nuevo(client, db_session, admin_token, indumentaria, instructor):
    _inspeccionar(db_session, indumentaria, instructor, resultado="apto")

    res = client.post(f"/api/certificados-indumentaria/generar/{indumentaria.id_indumentaria}", headers=_headers(admin_token))

    assert res.status_code == 200
    assert res.json()["message"] == "Certificado generado correctamente"

    creado = db_session.query(CertificadoIndumentaria).filter(
        CertificadoIndumentaria.id_indumentaria == indumentaria.id_indumentaria
    ).first()
    assert creado is not None
    assert creado.fecha_vencimiento == date.today() + timedelta(days=365)


def test_generar_desde_inspeccion_usa_la_mas_reciente_no_la_primera(client, db_session, admin_token, indumentaria, instructor):
    # Si tomara la primera inspección (no_apto) en vez de la más reciente (apto), rechazaría la generación.
    _inspeccionar(db_session, indumentaria, instructor, resultado="no_apto", fecha=date.today() - timedelta(days=10))
    _inspeccionar(db_session, indumentaria, instructor, resultado="apto", fecha=date.today())

    res = client.post(f"/api/certificados-indumentaria/generar/{indumentaria.id_indumentaria}", headers=_headers(admin_token))

    assert res.status_code == 200


def test_generar_desde_inspeccion_no_duplica_si_ya_hay_certificado_vigente(client, db_session, admin_token, indumentaria, instructor):
    _inspeccionar(db_session, indumentaria, instructor, resultado="apto")
    primera = client.post(f"/api/certificados-indumentaria/generar/{indumentaria.id_indumentaria}", headers=_headers(admin_token))
    id_primero = primera.json()["data"]["id_certificado_equipo"]

    segunda = client.post(f"/api/certificados-indumentaria/generar/{indumentaria.id_indumentaria}", headers=_headers(admin_token))

    assert segunda.status_code == 200
    assert segunda.json()["message"] == "El equipo ya tiene un certificado vigente"
    assert segunda.json()["data"]["id_certificado_equipo"] == id_primero
    assert db_session.query(CertificadoIndumentaria).filter(
        CertificadoIndumentaria.id_indumentaria == indumentaria.id_indumentaria
    ).count() == 1


def test_descargar_certificado_inexistente_responde_404(client, admin_token):
    res = client.get("/api/certificados-indumentaria/999999/descargar", headers=_headers(admin_token))

    assert res.status_code == 404


def test_descargar_certificado_caso_feliz_devuelve_pdf(client, db_session, admin_token, indumentaria):
    cert = CertificadoIndumentaria(
        id_indumentaria=indumentaria.id_indumentaria,
        fecha_emision=date(2026, 1, 1), fecha_vencimiento=date(2027, 1, 1), estado="apto",
    )
    db_session.add(cert)
    db_session.commit()
    db_session.refresh(cert)

    res = client.get(f"/api/certificados-indumentaria/{cert.id_certificado_equipo}/descargar", headers=_headers(admin_token))

    assert res.status_code == 200
    assert res.headers["content-type"] == "application/pdf"
    assert res.content.startswith(b"%PDF")
