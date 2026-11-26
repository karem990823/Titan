# Feedback de equipo, trabajo dividido y asignación de tareas

**Proyecto:** TITAN – Seguridad en Alturas SAS
**Equipo:** Johan Millán, Karem Barandica, Paula Gómez, Enrique Vasilescu

> La asignación de historias de usuario está en [`04-asignacion-tareas.md`](./04-asignacion-tareas.md) y la estimación por Planning Poker en [`05-planning-poker.md`](./05-planning-poker.md). Este documento consolida cómo se dividió el trabajo en la práctica y el feedback del equipo sobre cómo fue colaborar.

## 1. Cómo se dividió el trabajo (datos objetivos)

**Historias de usuario** — distribuidas de forma pareja desde la planificación (8 HU por integrante, ver `04-asignacion-tareas.md`).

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

*(completar en la reunión de equipo antes de la sustentación)*

**¿Qué funcionó bien?**

-

**¿Qué se puede mejorar?**

-

**¿Qué compromisos toma el equipo para lo que queda del proyecto?**

-

## 4. Feedback individual

*(cada integrante completa su propio bloque — dos o tres líneas por pregunta)*

### Johan Millán

- ¿Qué fue lo más retador de tu parte del proyecto?
- ¿Qué aprendiste que no sabías antes de este proyecto?
- ¿Cómo calificarías la comunicación del equipo (y por qué)?
- ¿Qué harías distinto si empezaras de nuevo?

### Karem Barandica

- ¿Qué fue lo más retador de tu parte del proyecto?
- ¿Qué aprendiste que no sabías antes de este proyecto?
- ¿Cómo calificarías la comunicación del equipo (y por qué)?
- ¿Qué harías distinto si empezaras de nuevo?

### Paula Gómez

- ¿Qué fue lo más retador de tu parte del proyecto?
- ¿Qué aprendiste que no sabías antes de este proyecto?
- ¿Cómo calificarías la comunicación del equipo (y por qué)?
- ¿Qué harías distinto si empezaras de nuevo?

### Enrique Vasilescu

- ¿Qué fue lo más retador de tu parte del proyecto?
- ¿Qué aprendiste que no sabías antes de este proyecto?
- ¿Cómo calificarías la comunicación del equipo (y por qué)?
- ¿Qué harías distinto si empezaras de nuevo?
