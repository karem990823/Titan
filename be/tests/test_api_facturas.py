from datetime import date

from App.Modulo_Cursos.models.detalle_factura_model import DetalleFactura
from App.Modulo_Cursos.models.factura_model import Factura
from App.Modulo_Cursos.models.metodo_pago_model import MetodoPago
from App.Modulo_Cursos.models.pago_model import Pago


def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_crear_factura_sin_detalles_caso_feliz(client, admin_token, empresa_a):
    res = client.post(
        "/api/facturas/",
        json={"fecha": "2026-01-10", "id_empresa": empresa_a.id_usuario, "numero_factura_externa": "FT-001"},
        headers=_headers(admin_token),
    )

    assert res.status_code == 200
    data = res.json()["data"]
    assert data["total"] == 0
    assert data["saldo_pendiente"] == 0
    assert data["estado"] == "pagada"  # saldo 0 -> pagada, aunque no haya pagos registrados


def test_crear_factura_con_detalles_inline(client, admin_token, empresa_a):
    # Mutación verificada: cambiar el límite de _estado_pago (saldo >= total) por (saldo > total)
    # hace fallar esta prueba (saldo == total exacto, sin pagos, debe seguir siendo "pendiente").
    res = client.post(
        "/api/facturas/",
        json={
            "fecha": "2026-01-10",
            "id_empresa": empresa_a.id_usuario,
            "detalles": [
                {"descripcion": "Curso A", "valor": 100000},
                {"descripcion": "Curso B", "valor": 50000},
            ],
        },
        headers=_headers(admin_token),
    )

    assert res.status_code == 200
    data = res.json()["data"]
    assert float(data["total"]) == 150000.0
    assert len(data["detalles"]) == 2
    assert data["estado"] == "pendiente"  # saldo == total, sin pagos


def test_crear_factura_con_empresa_inexistente_responde_404(client, admin_token):
    res = client.post(
        "/api/facturas/",
        json={"fecha": "2026-01-10", "id_empresa": 999999},
        headers=_headers(admin_token),
    )

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "La empresa indicada no existe"


def test_crear_factura_con_usuario_que_no_es_empresa_responde_400(client, admin_token, instructor):
    res = client.post(
        "/api/facturas/",
        json={"fecha": "2026-01-10", "id_empresa": instructor.id_usuario},
        headers=_headers(admin_token),
    )

    assert res.status_code == 400
    assert res.json()["detail"]["error"] == "El usuario indicado no está registrado como empresa"


def test_estado_parcial_cuando_el_saldo_es_mayor_a_cero_y_menor_al_total(client, db_session, admin_token, empresa_a):
    factura = Factura(fecha=date(2026, 1, 10), id_empresa=empresa_a.id_usuario)
    factura.detalles.append(DetalleFactura(descripcion="Curso", valor=100000))
    db_session.add(factura)
    db_session.commit()
    db_session.refresh(factura)

    metodo = MetodoPago(nombre="Efectivo")
    db_session.add(metodo)
    db_session.commit()
    db_session.refresh(metodo)

    db_session.add(Pago(fecha=date(2026, 1, 11), monto=40000, id_factura=factura.id_factura, id_metodo=metodo.id_metodo))
    db_session.commit()

    res = client.get(f"/api/facturas/{factura.id_factura}", headers=_headers(admin_token))

    assert res.status_code == 200
    data = res.json()["data"]
    assert float(data["saldo_pendiente"]) == 60000.0
    assert data["estado"] == "parcial"


def test_obtener_factura_inexistente_responde_404(client, admin_token):
    res = client.get("/api/facturas/999999", headers=_headers(admin_token))

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "No existe factura con ese ID"


def test_actualizar_factura_con_empresa_nueva_inexistente_responde_404(client, db_session, admin_token, empresa_a):
    factura = Factura(fecha=date(2026, 1, 10), id_empresa=empresa_a.id_usuario)
    db_session.add(factura)
    db_session.commit()
    db_session.refresh(factura)

    res = client.put(
        f"/api/facturas/{factura.id_factura}",
        json={"id_empresa": 999999},
        headers=_headers(admin_token),
    )

    assert res.status_code == 404


def test_actualizar_factura_caso_feliz(client, db_session, admin_token, empresa_a):
    factura = Factura(fecha=date(2026, 1, 10), id_empresa=empresa_a.id_usuario, numero_factura_externa="FT-OLD")
    db_session.add(factura)
    db_session.commit()
    db_session.refresh(factura)

    res = client.put(
        f"/api/facturas/{factura.id_factura}",
        json={"numero_factura_externa": "FT-NEW"},
        headers=_headers(admin_token),
    )

    assert res.status_code == 200
    db_session.refresh(factura)
    assert factura.numero_factura_externa == "FT-NEW"


def test_eliminar_factura_sin_pagos_caso_feliz(client, db_session, admin_token, empresa_a):
    factura = Factura(fecha=date(2026, 1, 10), id_empresa=empresa_a.id_usuario)
    db_session.add(factura)
    db_session.commit()
    db_session.refresh(factura)
    id_factura = factura.id_factura

    res = client.delete(f"/api/facturas/{id_factura}", headers=_headers(admin_token))

    assert res.status_code == 200
    assert db_session.query(Factura).filter(Factura.id_factura == id_factura).first() is None


def test_eliminar_factura_con_pagos_responde_400(client, db_session, admin_token, empresa_a):
    factura = Factura(fecha=date(2026, 1, 10), id_empresa=empresa_a.id_usuario)
    db_session.add(factura)
    db_session.commit()
    db_session.refresh(factura)

    metodo = MetodoPago(nombre="Transferencia")
    db_session.add(metodo)
    db_session.commit()
    db_session.refresh(metodo)

    db_session.add(Pago(fecha=date(2026, 1, 11), monto=10000, id_factura=factura.id_factura, id_metodo=metodo.id_metodo))
    db_session.commit()

    res = client.delete(f"/api/facturas/{factura.id_factura}", headers=_headers(admin_token))

    assert res.status_code == 400
    assert res.json()["detail"]["error"] == "La factura tiene pagos registrados, no puede eliminarse"
    assert db_session.query(Factura).filter(Factura.id_factura == factura.id_factura).first() is not None


def test_listar_detalles_por_factura_inexistente_responde_404(client, admin_token):
    res = client.get("/api/facturas/999999/detalles", headers=_headers(admin_token))

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "La factura indicada no existe"


def test_crear_detalle_de_factura_inexistente_responde_404(client, admin_token):
    res = client.post(
        "/api/facturas/999999/detalles",
        json={"descripcion": "X", "valor": 1000},
        headers=_headers(admin_token),
    )

    assert res.status_code == 404


def test_crear_detalle_con_valor_cero_responde_422(client, admin_token, db_session, empresa_a):
    factura = Factura(fecha=date(2026, 1, 10), id_empresa=empresa_a.id_usuario)
    db_session.add(factura)
    db_session.commit()
    db_session.refresh(factura)

    res = client.post(
        f"/api/facturas/{factura.id_factura}/detalles",
        json={"descripcion": "Gratis", "valor": 0},
        headers=_headers(admin_token),
    )

    assert res.status_code == 422  # Field(gt=0) rechaza 0 y negativos


def test_actualizar_detalle_factura_inexistente_responde_404(client, admin_token):
    res = client.put("/api/detalle-factura/999999", json={"descripcion": "X"}, headers=_headers(admin_token))

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "No existe detalle de factura con ese ID"


def test_actualizar_detalle_factura_caso_feliz(client, db_session, admin_token, empresa_a):
    factura = Factura(fecha=date(2026, 1, 10), id_empresa=empresa_a.id_usuario)
    factura.detalles.append(DetalleFactura(descripcion="Original", valor=1000))
    db_session.add(factura)
    db_session.commit()
    detalle = factura.detalles[0]

    res = client.put(
        f"/api/detalle-factura/{detalle.id_detalle}",
        json={"descripcion": "Corregido", "valor": 2000},
        headers=_headers(admin_token),
    )

    assert res.status_code == 200
    db_session.refresh(detalle)
    assert detalle.descripcion == "Corregido"
    assert float(detalle.valor) == 2000.0


def test_eliminar_detalle_factura_inexistente_responde_404(client, admin_token):
    res = client.delete("/api/detalle-factura/999999", headers=_headers(admin_token))

    assert res.status_code == 404


def test_eliminar_detalle_factura_caso_feliz(client, db_session, admin_token, empresa_a):
    factura = Factura(fecha=date(2026, 1, 10), id_empresa=empresa_a.id_usuario)
    factura.detalles.append(DetalleFactura(descripcion="Borrar", valor=1000))
    db_session.add(factura)
    db_session.commit()
    detalle = factura.detalles[0]
    id_detalle = detalle.id_detalle

    res = client.delete(f"/api/detalle-factura/{id_detalle}", headers=_headers(admin_token))

    assert res.status_code == 200
    assert db_session.query(DetalleFactura).filter(DetalleFactura.id_detalle == id_detalle).first() is None
