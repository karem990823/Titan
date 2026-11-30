import logging

from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session
from App.Modulo_Cursos.routes import (
    accidente_routes,
    alerta_routes,
    asistencia_routes,
    auth_routes,
    certificado_indumentaria_routes,
    certificado_routes,
    curso_routes,
    dashboard_routes,
    detalle_factura_routes,
    documento_routes,
    evaluacion_presentada_routes,
    evaluacion_routes,
    factura_routes,
    indumentaria_routes,
    inspeccion_indumentaria_routes,
    inscripcion_routes,
    iot_routes,
    metodo_pago_routes,
    pago_routes,
    pregunta_routes,
    programacion_routes,
    reporte_routes,
    respuesta_routes,
    resultado_routes,
    rol_routes,
    salud_routes,
    solicitud_contacto_routes,
    tipo_accidente_routes,
    tipo_identificacion_routes,
    usuario_routes
)
from App.Modulo_Cursos.config.database import engine, Base, SessionLocal, get_db
from App.Modulo_Cursos.controllers.alerta_controller import generar_alertas
from App.Modulo_Cursos.middleware.error_middleware import register_middlewares
from fastapi.exceptions import RequestValidationError
from App.Modulo_Cursos.exceptions import (
    validation_exception_handler,
    general_exception_handler
)

logger = logging.getLogger("titan.scheduler")
app_logger = logging.getLogger("titan.app")


def _tarea_generar_alertas():
    db = SessionLocal()
    try:
        generar_alertas(db)
    except Exception:
        logger.exception("Fallo la generación automática de alertas")
    finally:
        db.close()


# Nota: crear las tablas en el evento de arranque para evitar errores
# durante la importación si la base de datos no está disponible.

# 2. Inicializar la aplicación FastAPI
app = FastAPI(
    title="TITAN - Centro de Entrenamiento en Alturas",
    description=(
        "API del sistema de información de TITAN-ES Seguridad en Alturas: cursos, "
        "inscripciones, certificados, incidentes, facturación y reportes. "
        "Para autenticarte usa POST /api/auth/login y envía el token como Bearer."
    ),
    version="1.0.0"
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)


app.add_exception_handler(
    Exception,
    general_exception_handler
)
# Registrar middlewares (CORS y manejo de errores)
register_middlewares(app)


scheduler = BackgroundScheduler(timezone="UTC")


@app.on_event("startup")
def on_startup():
    try:
        Base.metadata.create_all(bind=engine)
        app_logger.info("Base de datos conectada: tablas verificadas")
    except Exception:
        app_logger.exception(
            "No se pudo conectar con la base de datos al iniciar. "
            "Revisa DB_HOST, DB_PORT, DB_USER y DB_PASSWORD en be/.env"
        )

    # Revisa certificados por vencer y facturas pendientes una vez al día;
    # también se puede disparar a mano desde /api/alertas/generar.
    scheduler.add_job(_tarea_generar_alertas, "interval", hours=24, id="generar_alertas", replace_existing=True)
    scheduler.start()


@app.on_event("shutdown")
def on_shutdown():
    scheduler.shutdown(wait=False)

# 4. Incluir las rutas del Módulo de Cursos
# Aquí conectamos el router que creamos en curso_routes.py
app.include_router(auth_routes.router)
app.include_router(curso_routes.router)
app.include_router(programacion_routes.router)
app.include_router(inscripcion_routes.router)
app.include_router(usuario_routes.router)
app.include_router(tipo_identificacion_routes.router)
app.include_router(salud_routes.router)
app.include_router(certificado_routes.router)
app.include_router(certificado_indumentaria_routes.router)
app.include_router(detalle_factura_routes.router)
app.include_router(documento_routes.router)
app.include_router(evaluacion_presentada_routes.router)
app.include_router(evaluacion_routes.router)
app.include_router(factura_routes.router)
app.include_router(indumentaria_routes.router)
app.include_router(inspeccion_indumentaria_routes.router)
app.include_router(metodo_pago_routes.router)
app.include_router(pago_routes.router)
app.include_router(pregunta_routes.router)
app.include_router(respuesta_routes.router)
app.include_router(resultado_routes.router)
app.include_router(rol_routes.router)
app.include_router(asistencia_routes.router)
app.include_router(accidente_routes.router)
app.include_router(alerta_routes.router)
app.include_router(tipo_accidente_routes.router)
app.include_router(reporte_routes.router)
app.include_router(dashboard_routes.router)
app.include_router(solicitud_contacto_routes.router)
app.include_router(iot_routes.router)

# 5. Ruta de bienvenida (opcional)
@app.get("/")
def root():
    return {
        "mensaje": "Bienvenido a la API de TITAN",
        "modulo": "Gestión Académica",
        "estado": "Online"
    }


@app.get("/health", tags=["Sistema"], summary="Estado de salud de la API")
def health(db: Session = Depends(get_db)):
    """Comprueba que la API está arriba y que responde la base de datos.

    Devuelve 200 si todo está bien y 503 si la base de datos no responde.
    Lo usa el healthcheck de Docker y sirve para diagnosticar el arranque.
    """
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        app_logger.exception("Health check: la base de datos no responde")
        return JSONResponse(
            status_code=503,
            content={"estado": "degradado", "base_de_datos": "sin conexión"},
        )
    return {"estado": "ok", "base_de_datos": "conectada", "version": app.version}