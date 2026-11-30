# Simulación de un dispositivo IoT — sensor de arnés

**Proyecto:** TITAN – Seguridad en Alturas SAS
**Alcance:** bonificación del programa, no es requisito obligatorio del proyecto.

## 1. Qué simula y por qué

No se dispone de hardware real (Arduino/ESP32 con acelerómetro) para esta entrega, así que esta funcionalidad **simula por software** un sensor que un trabajador llevaría en el arnés durante un trabajo en altura, y que reporta periódicamente su estado al backend de TITAN.

Se eligió simular justamente esto — y no un sensor genérico de temperatura o humedad — porque es lo que de verdad le importa a una empresa de seguridad en alturas: detectar en tiempo real una caída o una desconexión del punto de anclaje, y que eso quede registrado como un incidente real del sistema, no como un dato suelto que nadie revisa.

## 2. Qué pasa cuando el dispositivo reporta un evento

El dispositivo (real o, en este caso, simulado) envía al backend el trabajador al que pertenece, qué tipo de evento detectó y un valor numérico (por ejemplo, la magnitud del impacto):

- `lectura_normal`: todo bien, el backend solo confirma que la recibió.
- `caida_detectada` o `desconexion_arnes`: el backend **crea automáticamente un incidente** en el módulo de accidentes que ya existe en TITAN (`accidentes`, visible en la pantalla de Incidentes), con estado `abierto`, para que el equipo de seguridad lo revise y le dé seguimiento con el mismo flujo que ya usan para cualquier otro accidente.

No se creó una tabla ni una pantalla nueva para esto — se conecta directamente al módulo de incidentes existente, que es donde la empresa ya espera encontrar este tipo de evento.

## 3. Arquitectura

```
Sensor de arnés (simulado)              Backend TITAN
┌───────────────────────┐   HTTP POST   ┌──────────────────────────┐
│ scripts/simulador_iot │ ────────────▶ │ POST /api/iot/eventos    │
│  (genera lecturas     │  X-IoT-Key    │  - valida el trabajador  │
│   aleatorias cada     │               │  - si es caída/desconexión│
│   N segundos)         │               │    crea un Accidente      │
└───────────────────────┘               │    (estado "abierto")    │
                                         └──────────────────────────┘
```

**Por qué HTTP + API key y no MQTT:** un sensor real de este tipo normalmente hablaría MQTT (pensado para dispositivos de bajo consumo, con muchas lecturas pequeñas). Para esta simulación se usó HTTP simple porque reutiliza toda la infraestructura que ya tiene el backend (FastAPI, autenticación, pruebas con `TestClient`), es verificable con las mismas herramientas que el resto del proyecto, y no agrega un broker MQTT solo para una demostración. Si este prototipo se convirtiera en algo real con dispositivos físicos, MQTT sería la siguiente evolución natural.

**Por qué una API key y no un JWT de usuario:** un dispositivo no inicia sesión como una persona. Se usa una clave fija por variable de entorno (`IOT_API_KEY`, en el header `X-IoT-Key`) — el mismo patrón que usan la mayoría de integraciones máquina-a-máquina.

## 4. Cómo probarlo

```bash
# El backend ya expone POST /api/iot/eventos (ver be/App/Modulo_Cursos/routes/iot_routes.py)

# Una sola lectura normal
python scripts/simulador_iot.py --trabajador 1 --once

# Simulación continua (una lectura cada 10s, ocasionalmente anómala)
python scripts/simulador_iot.py --trabajador 1 --intervalo 10
```

Requiere `httpx` (ya es una dependencia del backend) y que el stack esté levantado (`./scripts/start.sh`).

## 5. Pruebas automatizadas

`be/tests/test_api_iot.py` cubre: lectura normal sin incidente, caída y desconexión creando un incidente `abierto`, trabajador inexistente (404), y la clave de dispositivo ausente o incorrecta (401). `App/Modulo_Cursos/controllers/iot_controller.py` queda con 100% de cobertura de línea.

## 6. Limitaciones conocidas

- Es una simulación de software, no hay sensor físico real.
- No hay reintentos ni cola si el backend está caído en el momento del evento (el dispositivo simplemente perdería esa lectura, igual que pasaría con un sensor real sin buffer local).
- Un mismo evento repetido crea un incidente nuevo cada vez — no hay deduplicación por ventana de tiempo, a diferencia del sistema de alertas de vencimiento que sí evita duplicados.
