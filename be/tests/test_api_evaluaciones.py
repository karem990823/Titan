from datetime import date

from App.Modulo_Cursos.models.evaluacion_model import Evaluacion
from App.Modulo_Cursos.models.evaluacion_presentada_model import EvaluacionPresentada
from App.Modulo_Cursos.models.pregunta_model import Pregunta
from App.Modulo_Cursos.models.respuesta_model import Respuesta


def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _evaluacion_con_pregunta(db_session, curso_obj, nombre_pregunta="¿2+2?"):
    evaluacion = Evaluacion(nombre="Examen teórico", id_curso=curso_obj.id_curso)
    pregunta = Pregunta(pregunta=nombre_pregunta)
    pregunta.respuestas.append(Respuesta(respuesta="4", es_correcta=True))
    pregunta.respuestas.append(Respuesta(respuesta="5", es_correcta=False))
    evaluacion.preguntas.append(pregunta)
    db_session.add(evaluacion)
    db_session.commit()
    db_session.refresh(evaluacion)
    return evaluacion


# --- Evaluación ---

def test_crear_evaluacion_sin_preguntas_caso_feliz(client, instructor_token, curso):
    res = client.post(
        "/api/evaluaciones/",
        json={"nombre": "Examen práctico", "id_curso": curso.id_curso},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 200
    assert res.json()["data"]["nombre"] == "Examen práctico"
    assert res.json()["data"]["preguntas"] == []


def test_crear_evaluacion_con_preguntas_y_respuesta_correcta_caso_feliz(client, instructor_token, curso):
    res = client.post(
        "/api/evaluaciones/",
        json={
            "nombre": "Examen",
            "id_curso": curso.id_curso,
            "preguntas": [{
                "pregunta": "¿Altura mínima para usar arnés?",
                "respuestas": [
                    {"respuesta": "1.5 metros", "es_correcta": True},
                    {"respuesta": "10 metros", "es_correcta": False},
                ],
            }],
        },
        headers=_headers(instructor_token),
    )

    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data["preguntas"]) == 1
    assert data["preguntas"][0]["respuestas"][0]["es_correcta"] is True


def test_crear_evaluacion_con_pregunta_sin_respuesta_correcta_responde_400(client, instructor_token, curso):
    res = client.post(
        "/api/evaluaciones/",
        json={
            "nombre": "Examen",
            "id_curso": curso.id_curso,
            "preguntas": [{
                "pregunta": "Pregunta sin respuesta válida",
                "respuestas": [
                    {"respuesta": "A", "es_correcta": False},
                    {"respuesta": "B", "es_correcta": False},
                ],
            }],
        },
        headers=_headers(instructor_token),
    )

    assert res.status_code == 400
    assert "no tiene ninguna respuesta correcta" in res.json()["detail"]["error"]


def test_listar_evaluaciones_incluye_curso_y_total_preguntas(client, db_session, instructor_token, curso):
    _evaluacion_con_pregunta(db_session, curso)

    res = client.get("/api/evaluaciones/", headers=_headers(instructor_token))

    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) == 1
    assert data[0]["total_preguntas"] == 1
    assert data[0]["curso_nombre"] == curso.nombre_curso


def test_obtener_evaluacion_detalle_incluye_es_correcta(client, db_session, instructor_token, curso):
    evaluacion = _evaluacion_con_pregunta(db_session, curso)

    res = client.get(f"/api/evaluaciones/{evaluacion.id_evaluacion}", headers=_headers(instructor_token))

    assert res.status_code == 200
    respuestas = res.json()["data"]["preguntas"][0]["respuestas"]
    assert any("es_correcta" in r for r in respuestas)


def test_obtener_evaluacion_para_presentar_oculta_es_correcta(client, db_session, instructor_token, curso):
    # Regla de seguridad: quien va a presentar el examen no debe recibir cuál
    # respuesta es la correcta en el cuerpo de la petición.
    evaluacion = _evaluacion_con_pregunta(db_session, curso)

    res = client.get(f"/api/evaluaciones/{evaluacion.id_evaluacion}/presentar", headers=_headers(instructor_token))

    assert res.status_code == 200
    respuestas = res.json()["data"]["preguntas"][0]["respuestas"]
    assert all("es_correcta" not in r for r in respuestas)
    assert all(set(r.keys()) == {"id_respuesta", "respuesta"} for r in respuestas)


def test_obtener_evaluacion_inexistente_responde_404(client, instructor_token):
    res = client.get("/api/evaluaciones/999999", headers=_headers(instructor_token))

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "No existe evaluación con ese ID"


def test_actualizar_evaluacion_caso_feliz(client, db_session, instructor_token, curso):
    evaluacion = _evaluacion_con_pregunta(db_session, curso)

    res = client.put(
        f"/api/evaluaciones/{evaluacion.id_evaluacion}",
        json={"nombre": "Nombre corregido"},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 200
    db_session.refresh(evaluacion)
    assert evaluacion.nombre == "Nombre corregido"


def test_eliminar_evaluacion_inexistente_responde_404(client, instructor_token):
    res = client.delete("/api/evaluaciones/999999", headers=_headers(instructor_token))

    assert res.status_code == 404


def test_eliminar_evaluacion_sin_presentaciones_caso_feliz(client, db_session, instructor_token, curso):
    evaluacion = _evaluacion_con_pregunta(db_session, curso)
    id_evaluacion = evaluacion.id_evaluacion

    res = client.delete(f"/api/evaluaciones/{id_evaluacion}", headers=_headers(instructor_token))

    assert res.status_code == 200
    assert db_session.query(Evaluacion).filter(Evaluacion.id_evaluacion == id_evaluacion).first() is None


def test_eliminar_evaluacion_con_presentaciones_responde_400(client, db_session, instructor_token, curso, empresa_a):
    evaluacion = _evaluacion_con_pregunta(db_session, curso)
    db_session.add(EvaluacionPresentada(id_usuario=empresa_a.id_usuario, id_evaluacion=evaluacion.id_evaluacion, fecha=date(2026, 1, 1)))
    db_session.commit()

    res = client.delete(f"/api/evaluaciones/{evaluacion.id_evaluacion}", headers=_headers(instructor_token))

    assert res.status_code == 400
    assert res.json()["detail"]["error"] == "La evaluación ya tiene presentaciones registradas"


# --- Pregunta ---

def test_listar_preguntas_por_evaluacion_inexistente_responde_404(client, instructor_token):
    res = client.get("/api/evaluaciones/999999/preguntas", headers=_headers(instructor_token))

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "La evaluación indicada no existe"


def test_listar_preguntas_por_evaluacion_caso_feliz(client, db_session, instructor_token, curso):
    evaluacion = _evaluacion_con_pregunta(db_session, curso)

    res = client.get(f"/api/evaluaciones/{evaluacion.id_evaluacion}/preguntas", headers=_headers(instructor_token))

    assert res.status_code == 200
    assert len(res.json()["data"]) == 1


def test_crear_pregunta_con_respuesta_correcta_caso_feliz(client, db_session, instructor_token, curso):
    evaluacion = Evaluacion(nombre="Examen", id_curso=curso.id_curso)
    db_session.add(evaluacion)
    db_session.commit()
    db_session.refresh(evaluacion)

    res = client.post(
        f"/api/evaluaciones/{evaluacion.id_evaluacion}/preguntas",
        json={"pregunta": "¿Nueva pregunta?", "respuestas": [
            {"respuesta": "Sí", "es_correcta": True},
            {"respuesta": "No", "es_correcta": False},
        ]},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 200
    assert len(res.json()["data"]["respuestas"]) == 2


def test_crear_pregunta_sin_respuesta_correcta_responde_400(client, db_session, instructor_token, curso):
    evaluacion = Evaluacion(nombre="Examen", id_curso=curso.id_curso)
    db_session.add(evaluacion)
    db_session.commit()
    db_session.refresh(evaluacion)

    res = client.post(
        f"/api/evaluaciones/{evaluacion.id_evaluacion}/preguntas",
        json={"pregunta": "¿Pregunta mala?", "respuestas": [
            {"respuesta": "A", "es_correcta": False},
            {"respuesta": "B", "es_correcta": False},
        ]},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 400
    assert res.json()["detail"]["error"] == "Debe incluir al menos una respuesta correcta"


def test_crear_pregunta_en_evaluacion_inexistente_responde_404(client, instructor_token):
    res = client.post(
        "/api/evaluaciones/999999/preguntas",
        json={"pregunta": "X"},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 404


def test_actualizar_pregunta_inexistente_responde_404(client, instructor_token):
    res = client.put("/api/preguntas/999999", json={"pregunta": "X"}, headers=_headers(instructor_token))

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "No existe pregunta con ese ID"


def test_actualizar_pregunta_caso_feliz(client, db_session, instructor_token, curso):
    evaluacion = _evaluacion_con_pregunta(db_session, curso)
    pregunta = evaluacion.preguntas[0]

    res = client.put(
        f"/api/preguntas/{pregunta.id_pregunta}",
        json={"pregunta": "Pregunta corregida"},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 200
    db_session.refresh(pregunta)
    assert pregunta.pregunta == "Pregunta corregida"


def test_eliminar_pregunta_inexistente_responde_404(client, instructor_token):
    res = client.delete("/api/preguntas/999999", headers=_headers(instructor_token))

    assert res.status_code == 404


def test_eliminar_pregunta_caso_feliz(client, db_session, instructor_token, curso):
    evaluacion = _evaluacion_con_pregunta(db_session, curso)
    pregunta = evaluacion.preguntas[0]
    id_pregunta = pregunta.id_pregunta

    res = client.delete(f"/api/preguntas/{id_pregunta}", headers=_headers(instructor_token))

    assert res.status_code == 200
    assert db_session.query(Pregunta).filter(Pregunta.id_pregunta == id_pregunta).first() is None


# --- Respuesta ---

def test_crear_respuesta_en_pregunta_inexistente_responde_404(client, instructor_token):
    res = client.post(
        "/api/preguntas/999999/respuestas",
        json={"respuesta": "X", "es_correcta": False},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "La pregunta indicada no existe"


def test_crear_respuesta_caso_feliz(client, db_session, instructor_token, curso):
    evaluacion = _evaluacion_con_pregunta(db_session, curso)
    pregunta = evaluacion.preguntas[0]

    res = client.post(
        f"/api/preguntas/{pregunta.id_pregunta}/respuestas",
        json={"respuesta": "Otra opción", "es_correcta": False},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 200
    assert res.json()["data"]["respuesta"] == "Otra opción"


def test_actualizar_respuesta_inexistente_responde_404(client, instructor_token):
    res = client.put("/api/respuestas/999999", json={"respuesta": "X"}, headers=_headers(instructor_token))

    assert res.status_code == 404


def test_actualizar_respuesta_caso_feliz(client, db_session, instructor_token, curso):
    evaluacion = _evaluacion_con_pregunta(db_session, curso)
    respuesta = evaluacion.preguntas[0].respuestas[1]  # la incorrecta

    res = client.put(
        f"/api/respuestas/{respuesta.id_respuesta}",
        json={"respuesta": "Corregida"},
        headers=_headers(instructor_token),
    )

    assert res.status_code == 200
    db_session.refresh(respuesta)
    assert respuesta.respuesta == "Corregida"


def test_eliminar_respuesta_inexistente_responde_404(client, instructor_token):
    res = client.delete("/api/respuestas/999999", headers=_headers(instructor_token))

    assert res.status_code == 404


def test_eliminar_respuesta_incorrecta_cuando_hay_otra_correcta_caso_feliz(client, db_session, instructor_token, curso):
    evaluacion = _evaluacion_con_pregunta(db_session, curso)
    incorrecta = evaluacion.preguntas[0].respuestas[1]
    id_respuesta = incorrecta.id_respuesta

    res = client.delete(f"/api/respuestas/{id_respuesta}", headers=_headers(instructor_token))

    assert res.status_code == 200
    assert db_session.query(Respuesta).filter(Respuesta.id_respuesta == id_respuesta).first() is None


def test_eliminar_la_unica_respuesta_correcta_responde_400(client, db_session, instructor_token, curso):
    evaluacion = _evaluacion_con_pregunta(db_session, curso)
    correcta = evaluacion.preguntas[0].respuestas[0]

    res = client.delete(f"/api/respuestas/{correcta.id_respuesta}", headers=_headers(instructor_token))

    assert res.status_code == 400
    assert res.json()["detail"]["error"] == "Es la única respuesta correcta de la pregunta"
    assert db_session.query(Respuesta).filter(Respuesta.id_respuesta == correcta.id_respuesta).first() is not None


def test_eliminar_respuesta_incorrecta_se_permite_aunque_no_haya_ninguna_correcta(client, db_session, instructor_token, curso):
    # Mutación verificada: cambiar "item.es_correcta and not otras_correctas" por "or"
    # hace fallar esta prueba — bloquearía borrar una respuesta incorrecta de una
    # pregunta que ya no tiene ninguna respuesta correcta, cosa que sí debe permitirse
    # (la regla solo protege la última respuesta CORRECTA, no cualquier respuesta).
    evaluacion = Evaluacion(nombre="Examen", id_curso=curso.id_curso)
    pregunta = Pregunta(pregunta="Pregunta con solo una respuesta incorrecta")
    pregunta.respuestas.append(Respuesta(respuesta="Única y mala", es_correcta=False))
    evaluacion.preguntas.append(pregunta)
    db_session.add(evaluacion)
    db_session.commit()
    id_respuesta = pregunta.respuestas[0].id_respuesta

    res = client.delete(f"/api/respuestas/{id_respuesta}", headers=_headers(instructor_token))

    assert res.status_code == 200
    assert db_session.query(Respuesta).filter(Respuesta.id_respuesta == id_respuesta).first() is None
