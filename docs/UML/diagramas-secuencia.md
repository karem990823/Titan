# Diagramas de secuencia — TITAN

**Proyecto:** TITAN – Seguridad en Alturas SAS

Cuatro flujos reales del sistema, elegidos porque cada uno ejercita una capa distinta de la arquitectura (autenticación, transacciones concurrentes, reglas de negocio encadenadas, e integración con el sensor IoT simulado de la bonificación). Los pasos y validaciones de cada diagrama están tomados directamente del código de los controladores, no son una versión idealizada del flujo.

## 1. Inicio de sesión (RF-001.8)

```mermaid
sequenceDiagram
    actor Cliente
    participant Routes as auth_routes
    participant Controller as auth_controller
    participant RateLimit as rate_limit
    participant DB as Base de datos
    participant Security as security (bcrypt/JWT)

    Cliente->>Routes: POST /api/auth/login {correo, password}
    Routes->>Controller: login(db, data, ip)
    Controller->>RateLimit: limite_excedido(ip + correo)
    alt más de 5 intentos en 15 min
        Controller-->>Cliente: 429 demasiados intentos
    else dentro del límite
        Controller->>DB: SELECT Usuario WHERE correo
        alt no existe o sin password_hash
            Controller->>RateLimit: registrar_intento_fallido
            Controller-->>Cliente: 401 credenciales inválidas
        else existe
            Controller->>Security: verify_password(password, hash)
            alt contraseña incorrecta
                Controller->>RateLimit: registrar_intento_fallido
                Controller-->>Cliente: 401 credenciales inválidas
            else contraseña correcta
                Controller->>RateLimit: limpiar_intentos
                alt rol = Participante
                    Controller-->>Cliente: 403 "usa la página pública"
                else cuenta inactiva
                    Controller-->>Cliente: 403 cuenta inactiva
                else rol permitido y cuenta activa
                    Controller->>Security: create_access_token({sub, rol})
                    Controller-->>Cliente: 200 {access_token, usuario}
                end
            end
        end
    end
```

## 2. Inscribir un participante a un curso (RF-003.2)

```mermaid
sequenceDiagram
    actor Instructor
    participant Routes as inscripcion_routes
    participant Controller as curso_controller
    participant DB as Base de datos

    Instructor->>Routes: POST /api/inscripciones/{id_programacion} {id_usuario}
    Routes->>Controller: inscribir_participante(db, id_prog, id_user)
    Controller->>DB: SELECT ProgramacionCurso ... FOR UPDATE (bloquea la fila)
    alt programación no existe
        Controller-->>Instructor: 404 no encontrada
    else existe
        Controller->>Controller: validar trabajador propio de la empresa
        Controller->>Controller: validar cupos disponibles
        Controller->>Controller: validar que no esté ya inscrito
        Controller->>Controller: validar aptitud médica vigente
        Controller->>Controller: validar certificado previo si es reentrenamiento
        alt alguna validación falla
            Controller-->>Instructor: 400/409 según la regla incumplida
        else todas pasan
            Controller->>DB: INSERT Inscripcion
            Controller->>DB: UPDATE ProgramacionCurso.cupos -= 1
            Note over Controller,DB: Todo dentro de un SAVEPOINT (begin_nested):<br/>el lock de la fila no se libera hasta el commit final,<br/>así dos inscripciones simultáneas no sobrevenden el cupo.
            Controller->>DB: COMMIT
            Controller-->>Instructor: 200 {estado: inscrito, cupos_restantes}
        end
    end
```

## 3. Presentar una evaluación y emisión automática del certificado (HU10)

```mermaid
sequenceDiagram
    actor Participante
    participant Routes as evaluacion_routes
    participant Controller as evaluacion_presentada_controller
    participant Emision as emision_certificado
    participant DB as Base de datos

    Participante->>Routes: POST /api/evaluaciones/{id}/presentar {id_usuario, respuestas[]}
    Routes->>Controller: presentar_evaluacion(db, id_evaluacion, data)
    Controller->>DB: cargar evaluación + preguntas + respuestas
    alt evaluación no existe
        Controller-->>Participante: 404
    else existe
        Controller->>Controller: validar que respondió todas las preguntas, una vez cada una
        alt incompleta
            Controller-->>Participante: 400
        else completa
            Controller->>Controller: calcular puntaje (correctas / total × 100)
            Controller->>DB: INSERT EvaluacionPresentada + Resultado
            Controller->>Emision: intentar_emitir_certificado(evaluacion, id_usuario, puntaje)
            alt puntaje < 70 (umbral aprobatorio)
                Emision-->>Controller: emitido=false, "no alcanzó el puntaje mínimo"
            else aprobó
                Emision->>DB: ¿tiene asistencia registrada (asistio=true) en ese curso?
                alt sin asistencia
                    Emision-->>Controller: emitido=false, "falta asistencia"
                else con asistencia
                    Emision->>DB: ¿ya existe certificado para este usuario+curso?
                    alt ya existe
                        Emision-->>Controller: emitido=true, código existente
                    else no existe
                        Emision->>DB: INSERT Certificado (código único, vigencia 365 días)
                        Emision-->>Controller: emitido=true, código nuevo
                    end
                end
            end
            Controller->>DB: COMMIT
            Controller-->>Participante: 200 {resultado, certificado_emitido, codigo}
        end
    end
```

## 4. Sensor de arnés simulado abre un incidente automáticamente (bonificación IoT)

```mermaid
sequenceDiagram
    participant Sensor as Sensor simulado<br/>(scripts/simulador_iot.py)
    participant Routes as iot_routes
    participant Deps as require_iot_api_key
    participant Controller as iot_controller
    participant DB as Base de datos

    Sensor->>Routes: POST /api/iot/eventos {id_trabajador, dispositivo, tipo_evento, valor}<br/>header X-IoT-Key
    Routes->>Deps: validar X-IoT-Key contra IOT_API_KEY
    alt clave ausente o incorrecta
        Deps-->>Sensor: 401 no autorizado
    else clave válida
        Routes->>Controller: registrar_evento(db, data)
        Controller->>DB: ¿existe el trabajador?
        alt no existe
            Controller-->>Sensor: 404
        else existe
            alt tipo_evento = lectura_normal
                Controller-->>Sensor: 200 {incidente_creado: false}
            else tipo_evento = caida_detectada o desconexion_arnes
                Controller->>DB: obtener o crear el TipoAccidente correspondiente
                Controller->>DB: INSERT Accidente (estado = "abierto", descripción autogenerada)
                Controller-->>Sensor: 200 {incidente_creado: true, id_accidente}
                Note over Controller,DB: El incidente queda igual que uno creado a mano:<br/>visible y gestionable desde la pantalla de Incidentes.
            end
        end
    end
```
