# Feedback de equipo, trabajo dividido y asignación de tareas

**Proyecto:** TITAN – Seguridad en Alturas SAS
**Equipo:** Johan Millán, Karem Barandica, Paula Gómez, Enrique Vasilescu

> La asignación de historias de usuario está en [`04-asignacion-tareas.md`](./04-asignacion-tareas.md) y la estimación por Planning Poker en [`05-planning-poker.md`](./05-planning-poker.md). Este documento consolida cómo se dividió el trabajo en la práctica y el feedback del equipo sobre cómo fue colaborar.

## 1. Cómo se dividió el trabajo (datos objetivos)

**Historias de usuario** — distribuidas de forma pareja desde la planificación (7 HU por integrante, 28 en total, ver `04-asignacion-tareas.md`).

**Commits al repositorio** (todo el historial, por autor):

| Integrante | Commits |
|---|---|
| Karem Barandica | 94 |
| Johan Millán | 17 |
| Enrique Vasilescu | 15 |
| Paula Gómez | 9 |

> Esta diferencia es real y vale la pena que el equipo la discuta en la retrospectiva (sección 3) — no se completa sola con que "alguien más commiteó", hay que hablar de por qué pasó y si fue por reparto de tareas, por disponibilidad de tiempo, o por otra razón.

**Rotación de capas de prueba** (bootcamp de testing, semanas 1-7 — detalle completo en [`../matriz-rotacion.md`](../matriz-rotacion.md)):

| Integrante | Capas trabajadas |
|---|---|
| Karem Barandica | E2E → BD → Front → API → E2E |
| Johan Millán | E2E → Front → Front → E2E → Front → E2E |
| Enrique Vasilescu | E2E → API → Front → BD → API → BD → E2E |
| Paula Gómez | E2E → E2E → Front → Front → BD → API → E2E |

## 2. Hallazgos y correcciones que salieron del trabajo en equipo

Durante la integración final del trabajo de todas las semanas aparecieron varios casos reales de qué pasa cuando el trabajo se reparte entre ramas distintas sin un punto de sincronización frecuente — vale la pena que el equipo los tenga presentes:

- Varias ramas de prueba (semanas 4 a 7) se crearon a partir de puntos distintos y nunca se volvieron a juntar entre sí durante semanas, lo que retrasó que el trabajo de todos quedara realmente integrado en `develop`.
- Dos integrantes anotaron la misma tarea en la matriz de rotación en semanas distintas, por trabajar en ramas que no se veían entre sí.
- Al integrar todo junto por primera vez aparecieron bugs reales que ningún PR individual había detectado por separado (ver `docs/REFLEXION/` y el historial de commits `fix:`), porque cada rama se probó aislada, no junto con el resto.

**Lección para las próximas semanas:** fusionar hacia `develop` con más frecuencia (al cerrar cada semana, no acumular varias) reduce tanto el riesgo de trabajo duplicado como el de bugs que solo aparecen al juntar todo.

## 3. Retrospectiva del equipo

**¿Qué funcionó bien?**

- **El reparto de historias fue parejo desde la planificación.** Cada integrante tuvo 7 HU con prioridad y estimación por Planning Poker, así que todos sabían qué les tocaba desde el primer sprint.
- **La rotación de capas de prueba.** Todos pasamos por E2E, Front, API y BD. Eso hizo que cualquiera pudiera revisar el PR de otro con criterio, y la regla de que el revisor fuera de otra capa nos obligó a leer código que no era el nuestro.
- **El CI como red de seguridad.** Tener `backend`, `frontend`, `integration` y `e2e` corriendo en cada PR, más la auditoría de dependencias, atrapó errores antes de que llegaran a `develop`. El defecto crítico #1 del registro (el build del frontend roto) se encontró así.
- **Las pruebas de integración contra MySQL real** (semana 6) encontraron bugs que las pruebas con SQLite no veían, como el error 500 con un `id_tipo` inexistente.

**¿Qué se puede mejorar?**

- **Integrar con más frecuencia.** Las ramas de las semanas 4 a 7 vivieron separadas durante semanas. Al juntarlas aparecieron bugs y trabajo duplicado en la matriz de rotación que nadie había visto por separado.
- **El trabajo de integración se concentró en una sola persona.** Por eso Karem tiene 94 commits frente a 9–17 del resto. Buena parte de esos commits son merges, correcciones de integración, CI y documentación transversal que terminó haciendo quien tenía las ramas más actualizadas. El trabajo de las historias sí estuvo repartido, pero la integración no se rotó como sí se rotaron las capas de prueba.
- **Llevar los defectos en un tracker desde el principio**, no reconstruirlos al final desde los commits y los comentarios de los PRs.
- **Algunos commits grandes** juntaban varios cambios. Eso hacía más difícil revisarlos y entender después el porqué de cada cambio.

**¿Qué compromisos toma el equipo para lo que queda del proyecto?**

- Fusionar a `develop` al cerrar cada semana, sin acumular ramas.
- Rotar el rol de integrador cada sprint, igual que rotamos las capas de prueba.
- Registrar cada defecto como *issue* de GitHub con etiquetas de severidad y estado en el momento en que se encuentra.
- Commits más pequeños, uno por cambio lógico, siempre con Conventional Commits.
- Una sincronización corta a mitad de semana para avisar en qué rama está cada uno y evitar trabajo duplicado.

## 4. Feedback individual

### Johan Millán

- **¿Qué fue lo más retador de tu parte del proyecto?** Los flujos de acceso: crear contraseña, olvidé mi contraseña y login. Tienen muchos casos borde (token vencido, correo inexistente, contraseña débil) y hubo que probarlos tanto en el componente como de punta a punta con Playwright.
- **¿Qué aprendiste que no sabías antes de este proyecto?** A escribir pruebas E2E que no dependan de datos de otros. En la semana 6 aprendí a que cada prueba cree sus propios datos en la BD real, para que no falle si alguien más cambió la base.
- **¿Cómo calificarías la comunicación del equipo (y por qué)?** Buena dentro de cada tarea, pero mejorable entre ramas. Sabíamos qué le tocaba a cada uno, pero no siempre en qué rama estaba su trabajo, y eso nos costó al integrar.
- **¿Qué harías distinto si empezaras de nuevo?** Subir mi trabajo a `develop` cada semana en vez de dejarlo en ramas aparte, y apoyar más en la integración para que no recayera en una sola persona.

### Karem Barandica

- **¿Qué fue lo más retador de tu parte del proyecto?** La integración final: juntar en `develop` las ramas de pruebas de todas las semanas, resolver los conflictos y corregir los bugs que solo aparecían al tener todo junto. También mantener el CI en verde cuando aparecían vulnerabilidades nuevas en las dependencias.
- **¿Qué aprendiste que no sabías antes de este proyecto?** A montar un pipeline de CI completo con Docker Compose, pruebas por capas y auditoría de dependencias. También aprendí que una prueba con SQLite no garantiza que funcione con MySQL real.
- **¿Cómo calificarías la comunicación del equipo (y por qué)?** Aceptable. Cumplimos las entregas, pero muchas veces me enteraba del estado de una rama al momento de integrarla, no antes. Eso hizo que la integración se acumulara.
- **¿Qué harías distinto si empezaras de nuevo?** Repartir la integración desde el inicio y pedir que cada uno fusionara su rama semanalmente, en lugar de asumirla yo al final. Así el trabajo y los commits habrían quedado más balanceados.

### Paula Gómez

- **¿Qué fue lo más retador de tu parte del proyecto?** La consulta pública de certificados y su contrato con el backend. Es la pantalla que usa el trabajador sin login, así que tenía que responder bien en todos los casos: con resultados, sin resultados y con datos inválidos.
- **¿Qué aprendiste que no sabías antes de este proyecto?** A usar dobles de prueba para el repositorio de usuarios y, después, a probar la misma API contra MySQL real. Ahí entendí por qué hacen falta los dos niveles.
- **¿Cómo calificarías la comunicación del equipo (y por qué)?** Buena para repartir tareas, pero faltó coordinar mejor. Por ejemplo, en la matriz de rotación quedó una tarea anotada dos veces porque no veíamos el trabajo de los demás.
- **¿Qué harías distinto si empezaras de nuevo?** Hacer commits más frecuentes y pequeños desde el principio, para que mi avance fuera visible en el repositorio y no solo al final.

### Enrique Vasilescu

- **¿Qué fue lo más retador de tu parte del proyecto?** Las pruebas de la capa de base de datos: programaciones y restricciones de usuarios contra MySQL real. Ahí apareció, por ejemplo, el defecto de `eliminar_programacion`, que respondía 500 para cualquier llamada.
- **¿Qué aprendiste que no sabías antes de este proyecto?** A usar dobles de prueba para el servicio de correo, de forma que se pueda probar el envío de activación y recuperación de contraseña sin mandar correos reales.
- **¿Cómo calificarías la comunicación del equipo (y por qué)?** Buena en lo planificado, pero mejorable en lo cotidiano. Hubiera ayudado una revisión corta a mitad de semana para saber en qué iba cada uno.
- **¿Qué harías distinto si empezaras de nuevo?** Fusionar mis ramas de prueba más seguido y registrar cada bug encontrado como *issue* en el momento, para no reconstruirlo después.
