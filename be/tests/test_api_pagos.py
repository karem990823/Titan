from datetime import date

from App.Modulo_Cursos.models.detalle_factura_model import DetalleFactura
from App.Modulo_Cursos.models.factura_model import Factura
from App.Modulo_Cursos.models.metodo_pago_model import MetodoPago
from App.Modulo_Cursos.models.pago_model import Pago


def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _factura_con_saldo(db_session, empresa, valor=100000):
    factura = Factura(fecha=date(2026, 1, 10), id_empresa=empresa.id_usuario)
    factura.detalles.append(DetalleFactura(descripcion="Curso", valor=valor))
    db_session.add(factura)
    db_session.commit()
    db_session.refresh(factura)
    return factura


def _metodo(db_session, nombre="Efectivo"):
    m = MetodoPago(nombre=nombre)
    db_session.add(m)
    db_session.commit()
    db_session.refresh(m)
    return m


def test_crear_pago_caso_feliz(client, db_session, admin_token, empresa_a):
    factura = _factura_con_saldo(db_session, empresa_a)
    metodo = _metodo(db_session)

    res = client.post(
        "/api/pagos/",
        json={"fecha": "2026-01-11", "monto": 40000, "id_factura": factura.id_factura, "id_metodo": metodo.id_metodo},
        headers=_headers(admin_token),
    )

    assert res.status_code == 200
    data = res.json()["data"]
    assert float(data["monto"]) == 40000.0
    assert data["metodo_pago"] == "Efectivo"


def test_crear_pago_con_factura_inexistente_responde_404(client, db_session, admin_token):
    metodo = _metodo(db_session)

    res = client.post(
        "/api/pagos/",
        json={"fecha": "2026-01-11", "monto": 1000, "id_factura": 999999, "id_metodo": metodo.id_metodo},
        headers=_headers(admin_token),
    )

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "La factura indicada no existe"


def test_crear_pago_con_metodo_inexistente_responde_404(client, db_session, admin_token, empresa_a):
    factura = _factura_con_saldo(db_session, empresa_a)

    res = client.post(
        "/api/pagos/",
        json={"fecha": "2026-01-11", "monto": 1000, "id_factura": factura.id_factura, "id_metodo": 999999},
        headers=_headers(admin_token),
    )

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "El método de pago indicado no existe"


def test_crear_pago_que_excede_el_saldo_responde_400(client, db_session, admin_token, empresa_a):
    factura = _factura_con_saldo(db_session, empresa_a, valor=100000)
    metodo = _metodo(db_session)

    res = client.post(
        "/api/pagos/",
        json={"fecha": "2026-01-11", "monto": 100001, "id_factura": factura.id_factura, "id_metodo": metodo.id_metodo},
        headers=_headers(admin_token),
    )

    assert res.status_code == 400
    assert "excede el saldo pendiente" in res.json()["detail"]["error"]


def test_crear_pago_por_el_monto_exacto_del_saldo_si_se_permite(client, db_session, admin_token, empresa_a):
    # Mutación verificada: cambiar "monto > saldo" por "monto >= saldo" hace fallar esta
    # prueba (pagar exactamente el saldo pendiente debe permitirse, no solo montos menores).
    factura = _factura_con_saldo(db_session, empresa_a, valor=100000)
    metodo = _metodo(db_session)

    res = client.post(
        "/api/pagos/",
        json={"fecha": "2026-01-11", "monto": 100000, "id_factura": factura.id_factura, "id_metodo": metodo.id_metodo},
        headers=_headers(admin_token),
    )

    assert res.status_code == 200


def test_listar_pagos_por_factura_incluye_saldo_pendiente(client, db_session, admin_token, empresa_a):
    factura = _factura_con_saldo(db_session, empresa_a, valor=100000)
    metodo = _metodo(db_session)
    db_session.add(Pago(fecha=date(2026, 1, 11), monto=30000, id_factura=factura.id_factura, id_metodo=metodo.id_metodo))
    db_session.commit()

    res = client.get(f"/api/facturas/{factura.id_factura}/pagos", headers=_headers(admin_token))

    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data["pagos"]) == 1
    assert float(data["saldo_pendiente"]) == 70000.0


def test_listar_pagos_por_factura_inexistente_responde_404(client, admin_token):
    res = client.get("/api/facturas/999999/pagos", headers=_headers(admin_token))

    assert res.status_code == 404


def test_obtener_pago_inexistente_responde_404(client, admin_token):
    res = client.get("/api/pagos/999999", headers=_headers(admin_token))

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "No existe pago con ese ID"


def test_actualizar_pago_al_mismo_monto_no_falla_por_excluir_su_propio_pago_del_saldo(client, db_session, admin_token, empresa_a):
    # _saldo_pendiente excluye el pago que se está editando (excluir_pago_id); si no lo
    # hiciera, re-guardar el mismo pago sin cambiar el monto fallaría por "exceder" un
    # saldo que ya incluye ese mismo pago como gastado.
    factura = _factura_con_saldo(db_session, empresa_a, valor=100000)
    metodo = _metodo(db_session)
    pago = Pago(fecha=date(2026, 1, 11), monto=100000, id_factura=factura.id_factura, id_metodo=metodo.id_metodo)
    db_session.add(pago)
    db_session.commit()
    db_session.refresh(pago)

    res = client.put(
        f"/api/pagos/{pago.id_pago}",
        json={"monto": 100000},
        headers=_headers(admin_token),
    )

    assert res.status_code == 200


def test_actualizar_pago_subiendo_el_monto_mas_alla_del_saldo_responde_400(client, db_session, admin_token, empresa_a):
    factura = _factura_con_saldo(db_session, empresa_a, valor=100000)
    metodo = _metodo(db_session)
    pago = Pago(fecha=date(2026, 1, 11), monto=50000, id_factura=factura.id_factura, id_metodo=metodo.id_metodo)
    db_session.add(pago)
    db_session.commit()
    db_session.refresh(pago)

    res = client.put(
        f"/api/pagos/{pago.id_pago}",
        json={"monto": 150000},
        headers=_headers(admin_token),
    )

    assert res.status_code == 400


def test_actualizar_pago_con_metodo_nuevo_inexistente_responde_404(client, db_session, admin_token, empresa_a):
    factura = _factura_con_saldo(db_session, empresa_a)
    metodo = _metodo(db_session)
    pago = Pago(fecha=date(2026, 1, 11), monto=10000, id_factura=factura.id_factura, id_metodo=metodo.id_metodo)
    db_session.add(pago)
    db_session.commit()
    db_session.refresh(pago)

    res = client.put(
        f"/api/pagos/{pago.id_pago}",
        json={"id_metodo": 999999},
        headers=_headers(admin_token),
    )

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "El método de pago indicado no existe"


def test_actualizar_pago_inexistente_responde_404(client, admin_token):
    res = client.put("/api/pagos/999999", json={"monto": 1000}, headers=_headers(admin_token))

    assert res.status_code == 404


def test_eliminar_pago_caso_feliz(client, db_session, admin_token, empresa_a):
    factura = _factura_con_saldo(db_session, empresa_a)
    metodo = _metodo(db_session)
    pago = Pago(fecha=date(2026, 1, 11), monto=10000, id_factura=factura.id_factura, id_metodo=metodo.id_metodo)
    db_session.add(pago)
    db_session.commit()
    db_session.refresh(pago)
    id_pago = pago.id_pago

    res = client.delete(f"/api/pagos/{id_pago}", headers=_headers(admin_token))

    assert res.status_code == 200
    assert db_session.query(Pago).filter(Pago.id_pago == id_pago).first() is None


def test_eliminar_pago_inexistente_responde_404(client, admin_token):
    res = client.delete("/api/pagos/999999", headers=_headers(admin_token))

    assert res.status_code == 404
