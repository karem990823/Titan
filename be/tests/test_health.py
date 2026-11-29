from App.Modulo_Cursos.config.database import get_db
from main import app


class _BaseDeDatosCaida:
    """Sesión falsa que simula MySQL apagado."""

    def execute(self, *args, **kwargs):
        raise RuntimeError("sin conexión")


def _get_db_caida():
    yield _BaseDeDatosCaida()


def test_health_ok_cuando_la_base_responde(client):
    res = client.get("/health")

    assert res.status_code == 200
    body = res.json()
    assert body["estado"] == "ok"
    assert body["base_de_datos"] == "conectada"
    assert body["version"] == app.version


def test_health_devuelve_503_si_la_base_no_responde(client):
    original = app.dependency_overrides[get_db]
    app.dependency_overrides[get_db] = _get_db_caida
    try:
        res = client.get("/health")
    finally:
        app.dependency_overrides[get_db] = original

    assert res.status_code == 503
    assert res.json() == {"estado": "degradado", "base_de_datos": "sin conexión"}


def test_swagger_publica_los_endpoints_principales(client):
    esquema = client.get("/openapi.json").json()

    assert "/health" in esquema["paths"]
    assert "/api/auth/login" in esquema["paths"]
