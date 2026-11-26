from datetime import timedelta

import pytest

from App.Modulo_Cursos.utils.security import (
    JWTError,
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


# ---------- Utilidades de seguridad (pruebas unitarias puras) ----------

def test_hash_password_no_guarda_texto_plano():
    hash_ = hash_password("MiClave123")

    assert hash_ != "MiClave123"
    assert hash_.startswith("$2")  # prefijo de bcrypt


def test_verify_password_acepta_la_correcta_y_rechaza_la_incorrecta():
    hash_ = hash_password("MiClave123")

    assert verify_password("MiClave123", hash_) is True
    assert verify_password("otraClave", hash_) is False


def test_token_contiene_el_usuario_y_el_rol():
    token = create_access_token({"sub": "7", "rol": "Administrador"})

    payload = decode_access_token(token)

    assert payload["sub"] == "7"
    assert payload["rol"] == "Administrador"
    assert "exp" in payload


def test_token_expirado_lanza_error():
    token = create_access_token({"sub": "7"}, expires_delta=timedelta(seconds=-10))

    with pytest.raises(JWTError):
        decode_access_token(token)


def test_token_manipulado_lanza_error():
    token = create_access_token({"sub": "7"})

    with pytest.raises(JWTError):
        decode_access_token(token + "x")


# ---------- Endpoints públicos y de catálogo ----------

def test_ruta_raiz_responde_online(client):
    res = client.get("/")

    assert res.status_code == 200
    assert res.json()["estado"] == "Online"


def test_tipos_identificacion_es_publico(client, tipo_cc):
    res = client.get("/api/tipos-identificacion/")

    assert res.status_code == 200
    assert {"id_tipo": tipo_cc.id_tipo, "nombre": "CC"} in res.json()


def test_roles_exige_autenticacion(client, roles):
    res = client.get("/api/roles/")

    assert res.status_code == 401


def test_lista_de_cursos_con_token(client, curso, instructor, instructor_token):
    res = client.get("/api/cursos/lista-cursos", headers={"Authorization": f"Bearer {instructor_token}"})

    assert res.status_code == 200
    assert {"id_curso": curso.id_curso, "nombre_curso": "Trabajador Autorizado"} in res.json()