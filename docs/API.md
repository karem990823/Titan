# Documentación de la API — TITAN (backend FastAPI)

API REST del backend de TITAN. Hay **123 endpoints**: 121 repartidos en 30 módulos de rutas, más `GET /` y `GET /health`. La fuente completa y siempre actualizada (parámetros, cuerpos de petición y respuestas) es Swagger: **http://localhost:8000/docs**.

## Convenciones

- **URL base:** `http://localhost:8000`
- **Formato:** JSON. Las respuestas exitosas usan `{"success": true, "message": "...", "data": ...}`.
- **Autenticación de personas:** tras `POST /api/auth/login` se recibe un `access_token` (JWT, 60 min por defecto). Se envía en cada petición con el encabezado `Authorization: Bearer <token>`.
- **Autenticación de dispositivos IoT:** `POST /api/iot/eventos` no usa JWT, sino el encabezado `X-IoT-Key` con el valor de la variable `IOT_API_KEY` (ver [`docs/IOT/simulacion-iot.md`](./IOT/simulacion-iot.md)).
- **Rutas sin token (confirmadas):** `POST /api/auth/login`, `POST /api/auth/olvide-password`, `POST /api/auth/restablecer-password`, `GET /api/tipos-identificacion/`, `GET /` y `GET /health`. Las demás requieren token y, según el caso, un rol específico (por ejemplo, `GET /api/usuarios/` es solo para administrador). Swagger muestra cuáles exigen autenticación.
- **Códigos de error:**

| Código | Significado |
|---|---|
| 401 | Sin token, token inválido o credenciales incorrectas |
| 403 | Rol sin permiso, cuenta inactiva o participante sin acceso |
| 422 | Datos inválidos (`{"success": false, "mensaje": "Error de validación", "errores": [...]}`) |
| 429 | Demasiados intentos de inicio de sesión (límite de 5) |
| 500 | Error interno, con `id_correlacion` para buscarlo en el log |

## Ejemplo rápido

```bash
# 1. Iniciar sesión
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"correo": "carlos@titan-es.com", "password": "123"}'

# 2. Usar el token
curl http://localhost:8000/api/auth/me -H "Authorization: Bearer <access_token>"
```

## Endpoints por módulo

### Alertas (3)

| Método | Ruta |
|---|---|
| POST | `/api/alertas/generar` |
| GET | `/api/alertas/` |
| GET | `/api/alertas/mis-alertas` |

### Asistencias (2)

| Método | Ruta |
|---|---|
| GET | `/api/asistencias/programacion/{id_programacion}` |
| POST | `/api/asistencias/programacion/{id_programacion}` |

### Autenticación (4)

| Método | Ruta |
|---|---|
| POST | `/api/auth/login` |
| POST | `/api/auth/olvide-password` |
| POST | `/api/auth/restablecer-password` |
| GET | `/api/auth/me` |

### Certificados (5)

| Método | Ruta |
|---|---|
| GET | `/api/certificados/` |
| GET | `/api/certificados/publico/buscar` |
| GET | `/api/certificados/publico/{id_certificado}/descargar` |
| GET | `/api/certificados/mis-trabajadores` |
| GET | `/api/certificados/{id_certificado}/descargar` |

### Certificados Indumentaria (7)

| Método | Ruta |
|---|---|
| GET | `/api/certificados-indumentaria/` |
| GET | `/api/certificados-indumentaria/{id_certificado_equipo}` |
| POST | `/api/certificados-indumentaria/` |
| PUT | `/api/certificados-indumentaria/{id_certificado_equipo}` |
| DELETE | `/api/certificados-indumentaria/{id_certificado_equipo}` |
| POST | `/api/certificados-indumentaria/generar/{id_indumentaria}` |
| GET | `/api/certificados-indumentaria/{id_certificado_equipo}/descargar` |

### Cursos (1)

| Método | Ruta |
|---|---|
| GET | `/api/cursos/lista-cursos` |

### Dashboard (1)

| Método | Ruta |
|---|---|
| GET | `/api/dashboard/resumen` |

### Detalle Factura (2)

| Método | Ruta |
|---|---|
| PUT | `/api/detalle-factura/{id_detalle}` |
| DELETE | `/api/detalle-factura/{id_detalle}` |

### Documentos (3)

| Método | Ruta |
|---|---|
| POST | `/api/documentos/{id_usuario}` |
| GET | `/api/documentos/usuario/{id_usuario}` |
| GET | `/api/documentos/{id_documento}/descargar` |

### Evaluaciones (9)

| Método | Ruta |
|---|---|
| GET | `/api/evaluaciones/` |
| GET | `/api/evaluaciones/{id_evaluacion}` |
| GET | `/api/evaluaciones/{id_evaluacion}/presentar` |
| POST | `/api/evaluaciones/` |
| PUT | `/api/evaluaciones/{id_evaluacion}` |
| DELETE | `/api/evaluaciones/{id_evaluacion}` |
| GET | `/api/evaluaciones/{id_evaluacion}/preguntas` |
| POST | `/api/evaluaciones/{id_evaluacion}/preguntas` |
| POST | `/api/evaluaciones/{id_evaluacion}/presentar` |

### Evaluaciones Presentadas (2)

| Método | Ruta |
|---|---|
| GET | `/api/evaluaciones-presentadas/` |
| GET | `/api/evaluaciones-presentadas/{id_presentada}` |

### Facturas (8)

| Método | Ruta |
|---|---|
| GET | `/api/facturas/` |
| GET | `/api/facturas/{id_factura}` |
| POST | `/api/facturas/` |
| PUT | `/api/facturas/{id_factura}` |
| DELETE | `/api/facturas/{id_factura}` |
| GET | `/api/facturas/{id_factura}/detalles` |
| POST | `/api/facturas/{id_factura}/detalles` |
| GET | `/api/facturas/{id_factura}/pagos` |

### Incidentes de seguridad (9)

| Método | Ruta |
|---|---|
| GET | `/api/accidentes/` |
| GET | `/api/accidentes/trabajador/{id_trabajador}` |
| POST | `/api/accidentes/` |
| PUT | `/api/accidentes/{id_accidente}` |
| DELETE | `/api/accidentes/{id_accidente}` |
| PATCH | `/api/accidentes/{id_accidente}/estado` |
| GET | `/api/accidentes/{id_accidente}/historial` |
| POST | `/api/accidentes/{id_accidente}/evidencia` |
| GET | `/api/accidentes/{id_accidente}/evidencia` |

### Indumentaria (5)

| Método | Ruta |
|---|---|
| GET | `/api/indumentaria/` |
| GET | `/api/indumentaria/{id_indumentaria}` |
| POST | `/api/indumentaria/` |
| PUT | `/api/indumentaria/{id_indumentaria}` |
| DELETE | `/api/indumentaria/{id_indumentaria}` |

### Inscripciones (2)

| Método | Ruta |
|---|---|
| POST | `/api/inscripciones/{id_programacion}` |
| GET | `/api/inscripciones/participantes/buscar` |

### Inspecciones Indumentaria (5)

| Método | Ruta |
|---|---|
| GET | `/api/inspecciones-indumentaria/` |
| GET | `/api/inspecciones-indumentaria/{id_inspeccion}` |
| POST | `/api/inspecciones-indumentaria/` |
| PUT | `/api/inspecciones-indumentaria/{id_inspeccion}` |
| DELETE | `/api/inspecciones-indumentaria/{id_inspeccion}` |

### IoT (1)

| Método | Ruta |
|---|---|
| POST | `/api/iot/eventos` |

### Métodos de Pago (5)

| Método | Ruta |
|---|---|
| GET | `/api/metodos-pago/` |
| GET | `/api/metodos-pago/{id_metodo}` |
| POST | `/api/metodos-pago/` |
| PUT | `/api/metodos-pago/{id_metodo}` |
| DELETE | `/api/metodos-pago/{id_metodo}` |

### Pagos (5)

| Método | Ruta |
|---|---|
| GET | `/api/pagos/` |
| GET | `/api/pagos/{id_pago}` |
| POST | `/api/pagos/` |
| PUT | `/api/pagos/{id_pago}` |
| DELETE | `/api/pagos/{id_pago}` |

### Preguntas (3)

| Método | Ruta |
|---|---|
| PUT | `/api/preguntas/{id_pregunta}` |
| DELETE | `/api/preguntas/{id_pregunta}` |
| POST | `/api/preguntas/{id_pregunta}/respuestas` |

### Programaciones (6)

| Método | Ruta |
|---|---|
| POST | `/api/programaciones/` |
| GET | `/api/programaciones/calendario` |
| GET | `/api/programaciones/{id_curso}` |
| GET | `/api/programaciones/{id_programacion}/inscritos` |
| PUT | `/api/programaciones/{id_programacion}` |
| DELETE | `/api/programaciones/{id_programacion}` |

### Reportes (6)

| Método | Ruta |
|---|---|
| POST | `/api/reportes/diario` |
| GET | `/api/reportes/` |
| GET | `/api/reportes/consolidados` |
| POST | `/api/reportes/cierre-mes` |
| GET | `/api/reportes/{id_reporte}/pdf` |
| GET | `/api/reportes/{id_reporte}` |

### Respuestas (2)

| Método | Ruta |
|---|---|
| PUT | `/api/respuestas/{id_respuesta}` |
| DELETE | `/api/respuestas/{id_respuesta}` |

### Resultados (3)

| Método | Ruta |
|---|---|
| GET | `/api/resultados/` |
| GET | `/api/resultados/usuario/{id_usuario}` |
| GET | `/api/resultados/{id_resultado}` |

### Roles (1)

| Método | Ruta |
|---|---|
| GET | `/api/roles/` |

### Salud (5)

| Método | Ruta |
|---|---|
| GET | `/api/salud/` |
| GET | `/api/salud/trabajador/{id_trabajador}` |
| POST | `/api/salud/` |
| PUT | `/api/salud/{id_salud}` |
| DELETE | `/api/salud/{id_salud}` |

### Solicitudes de contacto (3)

| Método | Ruta |
|---|---|
| POST | `/api/solicitudes-contacto/` |
| GET | `/api/solicitudes-contacto/` |
| PUT | `/api/solicitudes-contacto/{id_solicitud}` |

### Tipos de incidente (1)

| Método | Ruta |
|---|---|
| GET | `/api/tipos-accidente/` |

### Tipos Identificación (1)

| Método | Ruta |
|---|---|
| GET | `/api/tipos-identificacion/` |

### Usuarios (11)

| Método | Ruta |
|---|---|
| GET | `/api/usuarios/instructores` |
| GET | `/api/usuarios/buscar` |
| POST | `/api/usuarios/` |
| GET | `/api/usuarios/` |
| PUT | `/api/usuarios/{id_usuario}` |
| PATCH | `/api/usuarios/{id_usuario}/desactivar` |
| POST | `/api/usuarios/trabajadores` |
| GET | `/api/usuarios/trabajadores` |
| GET | `/api/usuarios/trabajadores/todos` |
| POST | `/api/usuarios/empresas/{id_empresa}/trabajadores` |
| GET | `/api/usuarios/empresas/{id_empresa}/trabajadores` |

### Sistema (2)

| Método | Ruta |
|---|---|
| GET | `/` |
| GET | `/health` |
| GET | `/health` |
