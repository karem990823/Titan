import pytest

from App.Modulo_Cursos.utils import rate_limit
from tests.helpers import crear_trabajador_apto


@pytest.fixture(autouse=True)
def limpiar_rate_limit():
    # El limitador de intentos vive en memoria del proceso: se limpia antes y
    # después de cada prueba para que unas no afecten a otras.
    rate_limit._intentos.clear()
    yield
    rate_limit._intentos.clear()


def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _login(client, correo, password):
    return client.post("/api/auth/login", json={"correo": correo, "password": password})


# ---------- Login ----------

def test_login_exitoso_devuelve_token_y_usuario(client, instructor):
    res = _login(client, "carlos@test.com", "123")

    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert body["data"]["access_token"]
    assert body["data"]["token_type"] == "bearer"
    assert body["data"]["usuario"]["rol_nombre"] == "Instructor"


def test_login_password_incorrecta(client, instructor):
    res = _login(client, "carlos@test.com", "clave-equivocada")

    assert res.status_code == 401
    assert res.json()["detail"]["error"] == "Correo o contraseña incorrectos"


def test_login_correo_no_registrado(client, roles):
    res = _login(client, "nadie@test.com", "123")

    assert res.status_code == 401
    assert res.json()["detail"]["error"] == "Correo o contraseña incorrectos"


def test_login_participante_no_tiene_acceso(client, db_session, roles, tipo_cc, empresa_a):
    crear_trabajador_apto(db_session, roles, empresa_a, tipo_cc, numero=3001, con_salud=False)

    res = _login(client, "trabajador3001@test.com", "123")

    assert res.status_code == 403
    assert "participantes" in res.json()["detail"]["error"].lower()


def test_login_cuenta_inactiva(client, db_session, instructor):
    instructor.estado_activo = False
    db_session.commit()

    res = _login(client, "carlos@test.com", "123")

    assert res.status_code == 403
    assert res.json()["detail"]["message"] == "Cuenta inactiva"


def test_login_se_bloquea_tras_5_intentos_fallidos(client, instructor):
    for _ in range(5):
        assert _login(client, "carlos@test.com", "mala").status_code == 401

    # Con el límite excedido, incluso la contraseña correcta es rechazada.
    res = _login(client, "carlos@test.com", "123")

    assert res.status_code == 429


def test_login_correo_con_formato_invalido(client):
    res = _login(client, "esto-no-es-un-correo", "123")

    assert res.status_code == 422
    assert res.json()["success"] is False


# ---------- Usuario autenticado (/me) ----------

def test_me_con_token_valido(client, instructor, instructor_token):
    res = client.get("/api/auth/me", headers=_headers(instructor_token))

    assert res.status_code == 200
    assert res.json()["data"]["correo"] == "carlos@test.com"


def test_me_sin_token(client):
    res = client.get("/api/auth/me")

    assert res.status_code == 401


def test_me_con_token_falso(client):
    res = client.get("/api/auth/me", headers=_headers("token-que-no-es-jwt"))

    assert res.status_code == 401


# ---------- Control de acceso por rol ----------

def test_instructor_no_puede_listar_usuarios_de_admin(client, instructor, instructor_token):
    res = client.get("/api/usuarios/", headers=_headers(instructor_token))

    assert res.status_code == 403
    assert res.json()["detail"]["message"] == "Acceso denegado"


# ---------- Recuperación de contraseña ----------

def test_olvide_password_respuesta_generica_si_correo_no_existe(client, roles):
    res = client.post("/api/auth/olvide-password", json={"correo": "fantasma@test.com"})

    assert res.status_code == 200
    assert "Si el correo está registrado" in res.json()["message"]


def test_restablecer_password_con_token_invalido(client):
    res = client.post(
        "/api/auth/restablecer-password",
        json={"token": "token-inexistente", "password": "nuevaClave123"},
    )

    assert res.status_code == 400


def test_restablecer_password_rechaza_clave_corta(client):
    res = client.post(
        "/api/auth/restablecer-password",
        json={"token": "cualquiera", "password": "corta"},
    )

    assert res.status_code == 422