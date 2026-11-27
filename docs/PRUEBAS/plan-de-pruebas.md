# Plan de pruebas — TITAN

**Proyecto:** TITAN – Seguridad en Alturas SAS
**Versión:** 1.0

## 1. Objetivo

Verificar que las reglas de negocio, los contratos de la API y los flujos críticos de usuario de TITAN funcionan correctamente, y detectar a tiempo regresiones al integrar el trabajo de los 4 integrantes del equipo.

## 2. Alcance

### Dentro del alcance

- Reglas de negocio del backend (inscripciones, validación de identificación, CRUD de usuarios, autenticación, límite de intentos de login).
- Contrato de la API: código de estado, cuerpo de la respuesta y `Content-Type` correctos ante casos felices, de validación y de error.
- Restricciones reales de la base de datos (claves foráneas, `UNIQUE`, longitud de columna) contra MySQL, no solo contra el SQLite en memoria que usan las pruebas unitarias.
- Componentes de React con lógica real (formularios, estados de carga/vacío/error, validación de campos).
- El cliente HTTP del frontend ante respuestas del backend simuladas (éxito, error de servidor, error de validación, respuesta no JSON).
- Flujos E2E de extremo a extremo en navegador real: consulta pública de certificados, login, registro de trabajadores.
- Estados del backend difíciles de provocar con datos reales (caído, vacío, inválido), simulados en el navegador con `page.route`.

### Fuera del alcance (por ahora)

- Pruebas de carga/rendimiento (concurrencia más allá del caso puntual de sobreventa de cupos, que sí se prueba).
- Pruebas de seguridad formales tipo pentesting (solo se cubre lo que aparece como efecto colateral de probar el contrato de errores: que no se filtren stack traces ni SQL en las respuestas).
- El prototipo de IoT (bonificación) tiene pruebas propias en `be/tests/test_api_iot.py`; el detalle de diseño está en [`docs/IOT/simulacion-iot.md`](../IOT/simulacion-iot.md), no en este plan.
- Pantallas de solo lectura sin lógica condicional (se prioriza cubrir primero las que sí tienen reglas: formularios, validaciones, estados).

## 3. Niveles de prueba

| Nivel | Qué verifica | Herramienta | Dónde vive |
|---|---|---|---|
| Unitario (backend) | Funciones y reglas de negocio aisladas: validadores de Pydantic, utilidades (hash de contraseña, JWT, límite de intentos) | pytest | `be/tests/*.py` |
| API (backend) | Endpoints completos vía `TestClient` de FastAPI: código, cuerpo, `Content-Type`, autenticación y autorización por rol | pytest + `fastapi.testclient` | `be/tests/test_api_*.py` |
| Integración (backend ↔ BD real) | Restricciones que solo existen en MySQL real (FKs, `UNIQUE`, tipos de columna) y que el SQLite en memoria no reproduce igual | pytest contra `db-test` (MySQL desechable) | `be/tests/integracion/` |
| Unitario / componente (frontend) | Lógica pura (validaciones) y componentes de React con interacción real del usuario | Vitest + Testing Library + MSW | `fe/frontend-titan/src/**/*.test.ts(x)` |
| Sistema / E2E | Flujos completos en navegador real, contra el stack levantado con Docker | Playwright | `e2e/tests/` |

## 4. Ambientes de prueba (aislados del de desarrollo)

Ningún nivel de prueba toca la base de datos de desarrollo (`titan`, puerto 3306) ni requiere datos reales de producción:

- **Unitario/API backend**: SQLite en un archivo temporal por test (`tests/conftest.py`, fixture `db_engine`), se crea y se destruye en cada corrida. No depende de Docker.
- **Integración backend**: un servicio adicional `db-test` en `docker-compose.yml` (perfil `integracion`, puerto 3307, esquema `titan_test`), que se levanta solo cuando se piden las pruebas de integración y nunca se usa para otra cosa.
- **Frontend**: Vitest corre en Node con `jsdom`; las llamadas HTTP se interceptan con MSW, así que nunca sale una petición real a la red.
- **E2E**: Playwright levanta el frontend en modo desarrollo (Vite) contra el backend y la base de datos reales de Docker, pero con datos semilla de prueba (`base/inserts.sql`) y generando datos únicos por corrida (`Date.now()` + aleatorio) para no depender de lo que haya dejado una corrida anterior.

## 5. Estado actual (medido, no estimado)

| | Backend | Frontend | E2E |
|---|---|---|---|
| Pruebas | 232 (213 unitarias/API + 19 de integración) | 108 | 18 |
| Cobertura real | 69% | 20% | — (no aplica cobertura de línea a E2E) |
| Meta del programa | 80% | 80% | — |

**358 pruebas automatizadas en total, todas en verde** (ver comando exacto para correr cada suite en el [README](../../README.md#pruebas)). El CI completo de la semana 8 (`.github/workflows/tests.yml`: jobs `backend`, `frontend`, `integration` con MySQL real, `e2e`) corre esto en cada PR, con artefactos de cobertura y de Playwright. La brecha hacia el 80% de cobertura está documentada y priorizada en [`docs/REFLEXION/reflexion-backends-y-deuda-tecnica.md`](../REFLEXION/reflexion-backends-y-deuda-tecnica.md) — el backend subió de 47% a 69% y el frontend de 13% a 20% en la última ronda de pruebas antes de la entrega, pero ninguno llegó al 80%: con el tiempo restante, se priorizó escribir pruebas reales sobre inflar el número.

## 6. Datos de prueba

- Backend unitario/API/integración: cada test crea sus propios datos vía fixtures (`roles`, `instructor`, `admin`, `empresa_a`, etc. en `conftest.py`) — nunca depende del contenido de `base/inserts.sql`.
- E2E: usa las credenciales semilla de `base/inserts.sql` para iniciar sesión, pero genera identificadores únicos (documentos, nombres) para cualquier dato que cree, evitando colisiones entre corridas.

## 7. Roles y responsabilidades

El equipo rotó por las 4 capas de prueba (Front, API, BD, E2E) semana a semana durante el bootcamp de testing — el detalle completo de quién trabajó qué capa, con qué pruebas y qué hallazgos, está en [`docs/matriz-rotacion.md`](../matriz-rotacion.md). La revisión de cada PR de pruebas la hacía siempre alguien que hubiera trabajado una capa distinta esa semana.

## 8. Criterios de entrada y salida

**Entrada** (para considerar una funcionalidad lista para probar): la historia de usuario tiene criterios de aceptación definidos (ver `docs/HISTORIAS DE USUARIO/`) y el endpoint/componente ya está implementado.

**Salida** (para considerar una funcionalidad probada): existe al menos un test de caso feliz, uno de validación/error, y — cuando aplica — uno de los valores límite de la regla. El umbral de cobertura configurado en CI (`be/.coveragerc`, `vite.config.ts`) no puede bajar entre PRs.

## 9. Riesgos conocidos

- La cobertura real (69% backend, 20% frontend) sigue lejos de la meta del 80% del bootcamp; ver priorización en la reflexión de deuda técnica. El backend se acercó bastante; el frontend tenía una base mucho más baja (13%) y 30+ pantallas sin ninguna prueba, así que llegar a 80% ahí requeriría más tiempo del que queda antes de la entrega.
- No hay un registro formal de defectos con severidad antes de este documento (ver [`registro-de-defectos.md`](./registro-de-defectos.md), que corrige esto retroactivamente con los hallazgos reales del proyecto).
