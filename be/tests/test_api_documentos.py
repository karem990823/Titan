from datetime import datetime, timedelta

from App.Modulo_Cursos.models.documento_model import Documento
from App.Modulo_Cursos.models.usuario_model import Usuario
from App.Modulo_Cursos.utils.security import create_access_token, hash_password


def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _crear_trabajador(db_session, roles, empresa, numero=1):
    t = Usuario(
        tipo_registro="trabajador", nombre="Trabajador", apellido=str(numero),
        correo=f"trabajador-doc-{numero}@test.com", password_hash=hash_password("123"),
        id_rol=roles["Participante"].id_rol, id_empresa=empresa.id_usuario, estado_activo=True,
    )
    db_session.add(t)
    db_session.commit()
    db_session.refresh(t)
    return t


def _archivo_pdf(contenido: bytes = b"%PDF-1.4 contenido de prueba"):
    return {"file": ("documento.pdf", contenido, "application/pdf")}


def test_subir_documento_caso_feliz_empresa_a_su_propio_trabajador(client, db_session, roles, empresa_a):
    trabajador = _crear_trabajador(db_session, roles, empresa_a)
    token = create_access_token(data={"sub": str(empresa_a.id_usuario), "rol": "Empresa"})

    res = client.post(
        f"/api/documentos/{trabajador.id_usuario}",
        files=_archivo_pdf(),
        data={"nombre": "Cédula", "descripcion": "Documento de identidad"},
        headers=_headers(token),
    )

    assert res.status_code == 200
    cuerpo = res.json()
    assert cuerpo["success"] is True
    assert cuerpo["data"]["nombre"] == "Cédula"

    guardado = db_session.query(Documento).filter(Documento.id_documento == cuerpo["data"]["id_documento"]).first()
    assert guardado.ruta_archivo.endswith(".pdf")


def test_subir_documento_a_usuario_inexistente_responde_404(client, admin_token):
    res = client.post(
        "/api/documentos/999999",
        files=_archivo_pdf(),
        data={"nombre": "Cédula"},
        headers=_headers(admin_token),
    )

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "No existe un usuario con ese ID"


def test_subir_documento_empresa_no_puede_subir_a_trabajador_de_otra_empresa(client, db_session, roles, empresa_a, empresa_b_token):
    trabajador_de_a = _crear_trabajador(db_session, roles, empresa_a)

    res = client.post(
        f"/api/documentos/{trabajador_de_a.id_usuario}",
        files=_archivo_pdf(),
        data={"nombre": "Cédula"},
        headers=_headers(empresa_b_token),
    )

    assert res.status_code == 403
    assert res.json()["detail"]["error"] == "No tienes permiso para acceder a los documentos de este usuario"


def test_subir_documento_con_tipo_no_permitido_responde_400(client, db_session, roles, empresa_a, empresa_b_token, admin_token):
    # Mutación verificada: forzar _detectar_tipo_real a aceptar cualquier contenido hace fallar esta prueba.
    trabajador = _crear_trabajador(db_session, roles, empresa_a)

    res = client.post(
        f"/api/documentos/{trabajador.id_usuario}",
        files={"file": ("archivo.txt", b"esto no es un PDF ni una imagen real", "text/plain")},
        data={"nombre": "Archivo raro"},
        headers=_headers(admin_token),
    )

    assert res.status_code == 400
    assert res.json()["detail"]["error"] == "Solo se permiten archivos PDF, JPG o PNG"


def test_subir_documento_que_excede_el_tamano_maximo_responde_400(client, db_session, roles, empresa_a, admin_token):
    trabajador = _crear_trabajador(db_session, roles, empresa_a)
    # Límite exacto: MAX_FILE_SIZE = 10 MB. Un byte por encima del límite debe rechazarse.
    contenido_grande = b"%PDF-1.4" + b"0" * (10 * 1024 * 1024)

    res = client.post(
        f"/api/documentos/{trabajador.id_usuario}",
        files={"file": ("grande.pdf", contenido_grande, "application/pdf")},
        data={"nombre": "Archivo grande"},
        headers=_headers(admin_token),
    )

    assert res.status_code == 400
    assert res.json()["detail"]["error"] == "El archivo supera el tamaño máximo permitido (10 MB)"


def test_subir_documento_detecta_jpg_por_contenido_no_por_extension(client, db_session, roles, empresa_a, admin_token):
    trabajador = _crear_trabajador(db_session, roles, empresa_a)
    # Firma JPEG real (\xff\xd8\xff) con nombre de archivo que dice ser PDF:
    # _detectar_tipo_real mira los bytes, no el nombre ni el Content-Type declarado.
    contenido_jpg = b"\xff\xd8\xff" + b"resto de bytes de una imagen"

    res = client.post(
        f"/api/documentos/{trabajador.id_usuario}",
        files={"file": ("foto.pdf", contenido_jpg, "application/pdf")},
        data={"nombre": "Foto"},
        headers=_headers(admin_token),
    )

    assert res.status_code == 200
    cuerpo = res.json()
    guardado = db_session.query(Documento).filter(Documento.id_documento == cuerpo["data"]["id_documento"]).first()
    assert guardado.ruta_archivo.endswith(".jpg")


def test_listar_documentos_por_usuario_ordenados_por_fecha_descendente(client, db_session, roles, empresa_a, admin_token):
    trabajador = _crear_trabajador(db_session, roles, empresa_a)
    viejo = Documento(
        nombre="Viejo", ruta_archivo="/tmp/viejo.pdf", id_usuario=trabajador.id_usuario,
        fecha_subida=datetime(2026, 1, 1),
    )
    nuevo = Documento(
        nombre="Nuevo", ruta_archivo="/tmp/nuevo.pdf", id_usuario=trabajador.id_usuario,
        fecha_subida=datetime(2026, 1, 1) + timedelta(days=10),
    )
    db_session.add_all([viejo, nuevo])
    db_session.commit()

    res = client.get(f"/api/documentos/usuario/{trabajador.id_usuario}", headers=_headers(admin_token))

    assert res.status_code == 200
    data = res.json()["data"]
    assert [d["nombre"] for d in data] == ["Nuevo", "Viejo"]


def test_listar_documentos_de_usuario_inexistente_responde_404(client, admin_token):
    res = client.get("/api/documentos/usuario/999999", headers=_headers(admin_token))

    assert res.status_code == 404


def test_listar_documentos_empresa_no_puede_ver_los_de_otra_empresa(client, db_session, roles, empresa_a, empresa_b_token):
    trabajador_de_a = _crear_trabajador(db_session, roles, empresa_a)

    res = client.get(f"/api/documentos/usuario/{trabajador_de_a.id_usuario}", headers=_headers(empresa_b_token))

    assert res.status_code == 403


def test_listar_documentos_un_instructor_si_puede_ver_los_de_cualquier_empresa(client, db_session, roles, empresa_a, instructor_token):
    # A diferencia de "Empresa", _validar_acceso no restringe a Instructor/Administrador.
    trabajador_de_a = _crear_trabajador(db_session, roles, empresa_a)
    db_session.add(Documento(nombre="Doc", ruta_archivo="/tmp/doc.pdf", id_usuario=trabajador_de_a.id_usuario))
    db_session.commit()

    res = client.get(f"/api/documentos/usuario/{trabajador_de_a.id_usuario}", headers=_headers(instructor_token))

    assert res.status_code == 200
    assert len(res.json()["data"]) == 1


def test_descargar_documento_inexistente_responde_404(client, admin_token):
    res = client.get("/api/documentos/999999/descargar", headers=_headers(admin_token))

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "No existe un documento con ese ID"


def test_descargar_documento_cuyo_archivo_ya_no_esta_en_disco_responde_404(client, db_session, roles, empresa_a, admin_token):
    trabajador = _crear_trabajador(db_session, roles, empresa_a)
    doc = Documento(nombre="Fantasma", ruta_archivo="/ruta/que/no/existe.pdf", id_usuario=trabajador.id_usuario)
    db_session.add(doc)
    db_session.commit()
    db_session.refresh(doc)

    res = client.get(f"/api/documentos/{doc.id_documento}/descargar", headers=_headers(admin_token))

    assert res.status_code == 404
    assert res.json()["detail"]["error"] == "El archivo ya no está disponible en el servidor"


def test_descargar_documento_empresa_no_puede_descargar_el_de_otra_empresa(client, db_session, roles, empresa_a, empresa_b_token):
    trabajador_de_a = _crear_trabajador(db_session, roles, empresa_a)
    doc = Documento(nombre="Doc", ruta_archivo="/tmp/no-importa.pdf", id_usuario=trabajador_de_a.id_usuario)
    db_session.add(doc)
    db_session.commit()
    db_session.refresh(doc)

    res = client.get(f"/api/documentos/{doc.id_documento}/descargar", headers=_headers(empresa_b_token))

    assert res.status_code == 403


def test_descargar_documento_caso_feliz_agrega_extension_si_falta(client, db_session, roles, empresa_a, admin_token):
    trabajador = _crear_trabajador(db_session, roles, empresa_a)

    subida = client.post(
        f"/api/documentos/{trabajador.id_usuario}",
        files=_archivo_pdf(b"%PDF-1.4 contenido real para descargar"),
        data={"nombre": "Cédula"},  # sin extensión en el nombre
        headers=_headers(admin_token),
    )
    id_documento = subida.json()["data"]["id_documento"]

    res = client.get(f"/api/documentos/{id_documento}/descargar", headers=_headers(admin_token))

    assert res.status_code == 200
    assert res.content == b"%PDF-1.4 contenido real para descargar"
    # Content-Disposition debe incluir el nombre con la extensión real agregada.
    assert ".pdf" in res.headers["content-disposition"]
