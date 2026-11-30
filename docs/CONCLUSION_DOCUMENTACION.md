# Conclusión de la documentación general del proyecto — TITAN

## 1. Qué se documentó

| Artefacto | Ubicación | Contenido |
|---|---|---|
| Requisitos | `docs/REQUISITOS/` | Requisitos funcionales y no funcionales |
| Historias de usuario | `docs/HISTORIAS DE USUARIO/` | 28 historias (HU 01 a HU 28) |
| Casos de uso | `docs/CASOS DE USO/` | 18 casos de uso (CU-001 a CU-018) |
| Restricciones | `docs/RESTRICCIONES/` | Regulatorias, técnicas, de tiempo y rendimiento, y de infraestructura |
| Modelo entidad–relación | `base/ER_TITAN.svg` y `base/ER TITAN.webp` | Diagrama del modelo de datos |
| Modelo relacional | `base/titan.sql` | 34 tablas con llaves y relaciones |
| Diagramas UML | `docs/UML/` | Diagramas de clases (6 secciones) y de secuencia (4 flujos) |
| Arquitectura | `docs/ARQUITECTURA/` | Cliente–servidor de 3 capas, stack y diagramas |
| Metodología ágil | `docs/SCRUM/` | Backlog, sprints, estimación, Planning Poker, asignación de tareas y feedback |
| API | `docs/API.md` y Swagger (`/docs`) | 123 endpoints |
| Pruebas | `docs/PRUEBAS/` y `docs/EVIDENCIAS/` | Plan de pruebas, registro de defectos y reporte de ejecución |
| IoT (bonificación) | `docs/IOT/simulacion-iot.md` | Sensor de arnés simulado y protocolo de comunicación |
| Reflexión técnica | `docs/REFLEXION/` | Comparación de backends y deuda técnica priorizada |

## 2. Trazabilidad

La documentación se conecta de punta a punta:

**Requisito → Historia de usuario → Caso de uso → Diagrama UML → Endpoint → Prueba**

Por ejemplo, el inicio de sesión (RF-001.8) tiene su diagrama de secuencia en `docs/UML/diagramas-secuencia.md`, se implementa en `POST /api/auth/login` y se verifica con las pruebas de `be/tests/test_auth.py`. La inscripción de participantes (RF-003.2) sigue el mismo recorrido y se prueba en `be/tests/test_inscripcion.py`. El sensor IoT simulado tiene su secuencia propia y su endpoint `POST /api/iot/eventos`, probado en `be/tests/test_api_iot.py`.

## 3. Conclusiones

1. **La documentación guió el desarrollo.** Los requisitos, historias y casos de uso definieron los módulos del backend (usuarios, cursos, inscripciones, certificados, incidentes, facturación y reportes), de modo que el código refleja el análisis.
2. **El modelo de datos respalda las reglas de negocio.** Las 34 tablas separan participantes, empresas, programaciones, evaluaciones, certificados, indumentaria y facturación, lo que permite validar cupos, aptitud médica y reentrenamiento.
3. **La arquitectura en capas facilita el mantenimiento.** Separar rutas, controladores, esquemas y modelos permite cambiar una parte sin romper las demás.
4. **Las restricciones condicionan el diseño.** La protección de datos personales y los tiempos máximos de búsqueda y de generación de informes influyeron en el control de acceso y en las consultas.
5. **Lo documentado es verificable.** El plan de pruebas, el registro de defectos y las suites automatizadas convierten las reglas escritas en comprobaciones que se ejecutan en cada Pull Request.
6. **El trabajo ágil quedó registrado.** Backlog, sprints, estimación por Planning Poker y asignación de tareas están en `docs/SCRUM/`, lo que permite rastrear quién hizo qué.

## 4. Pendientes y mejoras

- Subir la cobertura de pruebas hacia la meta del 80 % (el plan de pruebas documenta la brecha en backend y frontend).
- Registrar los defectos nuevos como Issues de GitHub con el label `bug`, además de en `registro-de-defectos.md`.
- Mantener la documentación sincronizada con el código cada vez que cambie un modelo o un endpoint.
