def test_eliminar_programacion_inexistente_responde_404(client, instructor_token):
    res = client.delete(
        "/api/programaciones/99999", headers={"Authorization": f"Bearer {instructor_token}"}
    )

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "No existe una programación con ese ID"