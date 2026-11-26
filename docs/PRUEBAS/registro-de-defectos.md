# Registro de defectos — TITAN

Defectos reales encontrados durante el desarrollo y las pruebas del proyecto, con severidad, estado y la corrección aplicada. Todos están **cerrados** (corregidos y verificados con una prueba que falla antes del fix y pasa después).

> Escala de severidad: **Crítica** (bloquea el funcionamiento o el despliegue para todo el mundo) · **Alta** (un flujo de negocio real falla o se expone un error interno) · **Media** (un dato queda inconsistente o una prueba no cumple su propósito, sin romper producción) · **Baja** (limpieza, sin impacto funcional).

| # | Defecto | Severidad | Cómo se encontró | Corrección | Commit |
|---|---|---|---|---|---|
| 1 | MSW renombró `onUnhandledRequest` a `onUnhandledFrame` entre versiones; el código seguía usando el nombre viejo. Rompía `tsc -b`, lo que a su vez rompía **el build de producción completo del frontend** (`docker compose up --build fe` fallaba) | Crítica | Verificación final de que el proyecto compila, no solo que las pruebas pasan (`pnpm test` no hace el chequeo de tipos estricto que sí hace `tsc -b`) | Renombrar la opción | `0395222` |
| 2 | `eliminar_programacion` (DELETE `/api/programaciones/{id}`) respondía **500** en vez de 409/404 para **cualquier** llamada, incluso sin conflicto — el cálculo de `tiene_inscritos` había quedado mal indentado dentro de un `if` que nunca se ejecutaba cuando la programación sí existía | Alta | Prueba de API de la capa BD (semana 4) | Reordenar la lógica: 404 si no existe, 409 si tiene inscritos | `34fdc84` |
| 3 | Crear/actualizar un usuario con un `id_tipo` (tipo de documento) inexistente respondía **500** en vez de 400 — violaba la foreign key en MySQL real, pero el SQLite de las pruebas unitarias no tiene esa restricción, así que nadie lo había visto | Alta | Prueba de integración contra MySQL real (semana 6) | Agregar `_validar_tipo_existe`, igual que ya existía para `id_rol` | `abe4459` |
| 4 | Registrar un trabajador con un número de documento ya existente no se validaba — una prueba lo esperaba y otra ya lo había documentado como hallazgo con `test.fail()` | Media | Prueba E2E contra BD real (semana 6) | Agregar `_validar_documento_disponible` | `abe4459` |
| 5 | `scripts/start.sh`, `scripts/stop.sh` y `base/test-init.sh` tenían finales de línea CRLF — exactamente como el README dice correrlos (`./scripts/start.sh`), fallan con "bad interpreter" en Linux/Mac o dentro de un contenedor | Alta | Verificación de que el despliegue documentado en el README funciona de verdad | Convertir a LF + `.gitattributes` (`*.sh text eol=lf`) para que no vuelva a pasar | `abe4459` |
| 6 | `vite@8.0.16` tenía 5 vulnerabilidades conocidas (1 alta, 3 moderadas, 1 baja), detectadas por `pnpm audit --audit-level moderate` | Alta | Auditoría de dependencias en CI | Actualizar a `vite@8.3.5` | `af09cab` |
| 7 | `Mensaje-sin-certificados.spec.js` no importaba `test`/`expect` de Playwright, lo que abortaba la **colección de toda la suite E2E** (los 9 tests de ese momento), no solo ese archivo | Media | Ejecutar la suite E2E completa, no solo el archivo nuevo | Agregar el import faltante | `d648f36` |
| 8 | El `<label>` del componente `Field.tsx` (usado en 86 lugares de la app) no estaba asociado a su `<input>`/`<select>` — ni lectores de pantalla ni consultas accesibles (`getByLabelText`) lo encontraban | Media | Escribir pruebas de componente con Testing Library (semana 3) | Asociar label e input automáticamente con `useId()`, sin tocar los 86 usos existentes | `4f7fda9` |
| 9 | `be/test_seguridad.py` vivía fuera de `be/tests/`; `pytest.ini` tiene `testpaths = tests`, así que **nunca se ejecutaba ni se contaba en cobertura** a pesar de tener 10 pruebas reales | Baja | Revisión final antes de fusionar a `develop` | Mover el archivo a `be/tests/` | `040825d` |
| 10 | Una carpeta `Titan` quedó commiteada como referencia de submódulo roto (clon anidado por accidente) | Baja | Revisión del diff al fusionar una rama | Quitar la referencia del índice de git | `9d8bcd8` |

## Cómo registrar nuevos defectos de aquí en adelante

El repositorio ya tiene el label `bug` configurado en GitHub pero no se estaba usando. Para cada defecto nuevo: crear un Issue con ese label, indicar severidad en el título o en un comentario, y cerrarlo referenciando el commit que lo corrige (`Fixes #<número>` en el mensaje del commit lo cierra automáticamente).
