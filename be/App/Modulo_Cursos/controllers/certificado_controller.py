from datetime import date

from fastapi import HTTPException, Response, status
from sqlalchemy.orm import Session, joinedload

from App.Modulo_Cursos.models.certificado_model import Certificado
from App.Modulo_Cursos.models.inscripcion_model import Inscripcion
from App.Modulo_Cursos.models.programacion_model import ProgramacionCurso
from App.Modulo_Cursos.models.usuario_model import Usuario
from App.Modulo_Cursos.utils.pdf_certificado import generar_pdf_certificado
from App.Modulo_Cursos.utils.response import api_response


def _certificado_no_encontrado() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=api_response(
            success=False,
            message="Certificado no encontrado",
            error="No existe un certificado con esos datos"
        )
    )


def _serializar(cert: Certificado) -> dict:
    return {
        "id_certificado": cert.id_certificado,
        "codigo": cert.codigo,
        "fecha_emision": cert.fecha_emision,
        "fecha_vencimiento": cert.fecha_vencimiento,
        "id_usuario": cert.id_usuario,
        "id_curso": cert.id_curso,
        "curso_nombre": cert.curso.nombre_curso if cert.curso else None,
    }


def _serializar_publico(cert: Certificado) -> dict:
    nombre_completo = " ".join(
        parte for parte in [cert.usuario.nombre, cert.usuario.apellido] if parte
    ) if cert.usuario else None

    return {
        "id_certificado": cert.id_certificado,
        "nombre_completo": nombre_completo,
        "curso_nombre": cert.curso.nombre_curso if cert.curso else None,
        "codigo": cert.codigo,
        "fecha_emision": cert.fecha_emision,
        "fecha_vencimiento": cert.fecha_vencimiento,
        "vigente": bool(cert.fecha_vencimiento and cert.fecha_vencimiento >= date.today()),
    }


def verificar_por_codigo(db: Session, codigo: str) -> dict:
    certificado = _query_certificados(db).filter(Certificado.codigo == codigo).first()

    if not certificado:
        raise _certificado_no_encontrado()

    return api_response(
        success=True,
        message="Certificado verificado correctamente",
        data=_serializar_publico(certificado)
    )


def _query_certificados(db: Session):
    return db.query(Certificado).options(
        joinedload(Certificado.usuario),
        joinedload(Certificado.curso),
    )


def _datos_extra_pdf(db: Session, certificado: Certificado) -> dict:
    """Empresa e instructor reales del trabajador/curso, para imprimirlos en el PDF.

    Son datos que no viven en Certificado: la empresa se resuelve por el
    id_empresa del trabajador, y el instructor por la última programación de
    ese curso en la que se inscribió (Certificado no guarda id_programacion).
    """
    empresa_nombre = None
    empresa_nit = None
    if certificado.usuario and certificado.usuario.id_empresa:
        empresa = db.query(Usuario).filter(Usuario.id_usuario == certificado.usuario.id_empresa).first()
        if empresa:
            empresa_nombre = empresa.nombre
            empresa_nit = str(empresa.nit) if empresa.nit else None

    instructor_nombre = None
    if certificado.usuario and certificado.id_curso:
        programacion = db.query(ProgramacionCurso).join(
            Inscripcion, Inscripcion.id_programacion == ProgramacionCurso.id_programacion
        ).options(joinedload(ProgramacionCurso.instructor)).filter(
            Inscripcion.id_usuario == certificado.id_usuario,
            ProgramacionCurso.id_curso == certificado.id_curso,
        ).order_by(ProgramacionCurso.fecha.desc()).first()
        if programacion and programacion.instructor:
            instructor_nombre = " ".join(
                parte for parte in [programacion.instructor.nombre, programacion.instructor.apellido] if parte
            )

    return {
        "empresa_nombre": empresa_nombre,
        "empresa_nit": empresa_nit,
        "instructor_nombre": instructor_nombre,
    }


def listar_certificados(db: Session) -> dict:
    certificados = _query_certificados(db).all()
    return api_response(
        success=True,
        message="Certificados obtenidos correctamente",
        data=[_serializar(c) for c in certificados]
    )


# --- Consulta pública (sin autenticación) ---

def buscar_publico(db: Session, id_tipo: int, numero_identificacion: int) -> dict:
    certificados = _query_certificados(db).join(Usuario).filter(
        Usuario.id_tipo == id_tipo,
        Usuario.numero_identificacion == numero_identificacion,
        Usuario.tipo_registro == "trabajador",
    ).all()

    return api_response(
        success=True,
        message="Consulta realizada correctamente",
        data=[_serializar_publico(c) for c in certificados]
    )


def descargar_publico(db: Session, id_certificado: int, id_tipo: int, numero_identificacion: int) -> Response:
    certificado = _query_certificados(db).filter(
        Certificado.id_certificado == id_certificado
    ).first()

    if (
        not certificado
        or not certificado.usuario
        or certificado.usuario.id_tipo != id_tipo
        or certificado.usuario.numero_identificacion != numero_identificacion
    ):
        # Mismo error tanto si el certificado no existe como si el tipo+número
        # no coinciden con su dueño: evita que alguien confirme por fuerza
        # bruta la existencia de un id_certificado ajeno.
        raise _certificado_no_encontrado()

    pdf_bytes = generar_pdf_certificado(certificado, **_datos_extra_pdf(db, certificado))
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="certificado-{certificado.codigo or certificado.id_certificado}.pdf"'
        }
    )


# --- Empresa: certificados de sus propios trabajadores ---

def listar_mis_trabajadores(db: Session, empresa_actual: Usuario) -> dict:
    certificados = _query_certificados(db).join(Usuario).filter(
        Usuario.id_empresa == empresa_actual.id_usuario
    ).all()

    return api_response(
        success=True,
        message="Certificados obtenidos correctamente",
        data=[_serializar(c) for c in certificados]
    )


def descargar_certificado(db: Session, id_certificado: int, current_user: Usuario) -> Response:
    certificado = _query_certificados(db).filter(
        Certificado.id_certificado == id_certificado
    ).first()

    if not certificado:
        raise _certificado_no_encontrado()

    rol_actual = current_user.rol.nombre_rol if current_user.rol else None
    if rol_actual == "Empresa":
        if not certificado.usuario or certificado.usuario.id_empresa != current_user.id_usuario:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=api_response(
                    success=False,
                    message="Acceso denegado",
                    error="Este certificado no pertenece a un trabajador de tu empresa"
                )
            )

    pdf_bytes = generar_pdf_certificado(certificado, **_datos_extra_pdf(db, certificado))
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="certificado-{certificado.codigo or certificado.id_certificado}.pdf"'
        }
    )
