from App.Modulo_Cursos.models.usuario_model import Usuario


def test_registrar_dos_veces_el_mismo_documento_responde_400_y_deja_una_sola_fila(
    client, db_session, tipo_cc, empresa_b_token
):
    # Arrange
    cuerpo = {"nombre": "Marta", "apellido": "Ruiz", "id_tipo": tipo_cc.id_tipo, "numero_identificacion": 7001}
    headers = {"Authorization": f"Bearer {empresa_b_token}"}

    # Act
    primero = client.post("/api/usuarios/trabajadores", json=cuerpo, headers=headers)
    segundo = client.post("/api/usuarios/trabajadores", json=cuerpo, headers=headers)

    # Assert: la respuesta Y lo que quedó en la BD real
    assert primero.status_code == 200
    assert segundo.status_code == 400
    assert (
        db_session.query(Usuario)
        .filter(Usuario.tipo_registro == "trabajador", Usuario.numero_identificacion == 7001)
        .count()
        == 1
    )