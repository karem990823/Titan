# Diagramas de clases — TITAN

**Proyecto:** TITAN – Seguridad en Alturas SAS

Estos diagramas representan las clases del modelo de datos del backend (`be/App/Modulo_Cursos/models/`, SQLAlchemy ORM), agrupadas por módulo de negocio para que cada diagrama sea legible. Son el equivalente en notación UML del diagrama entidad-relación ya existente en [`base/ER_TITAN.svg`](../../base/ER_TITAN.svg) — ese diagrama describe el esquema de la base de datos; estos describen las clases de Python que lo mapean, con sus relaciones de navegación (`relationship()`).

`Usuario` aparece en casi todos los diagramas porque es la única tabla de personas del sistema (participantes, trabajadores, empresas, instructores y administradores son todos un `Usuario`, diferenciados por `tipo_registro` e `id_rol`) — se repite como referencia en cada grupo en vez de forzar un único diagrama gigante.

## 1. Usuarios y autenticación (RF-001)

```mermaid
classDiagram
    class Usuario {
        +int id_usuario
        +string tipo_registro
        +string nombre
        +string apellido
        +int numero_identificacion
        +int nit
        +string direccion
        +int telefono
        +string password_hash
        +string correo
        +bool estado_activo
    }
    class Rol {
        +int id_rol
        +string nombre_rol
    }
    class TipoIdentificacion {
        +int id_tipo
        +string nombre
    }
    class PasswordResetToken {
        +int id_token
        +string token_hash
        +datetime fecha_expiracion
        +bool usado
    }

    Usuario "*" --> "1" Rol : id_rol
    Usuario "*" --> "0..1" TipoIdentificacion : id_tipo
    Usuario "*" --> "0..1" Usuario : id_empresa (trabajador de)
    PasswordResetToken "*" --> "1" Usuario : id_usuario
```

## 2. Académico (RF-003)

```mermaid
classDiagram
    class Curso {
        +int id_curso
        +string nombre_curso
        +int intensidad_horaria
    }
    class ProgramacionCurso {
        +int id_programacion
        +date fecha
        +time hora
        +int cupos
    }
    class Inscripcion {
        +int id_inscripcion
        +string estado
        +date fecha_inscripcion
        +float nota_teorica
        +float nota_practica
    }
    class Asistencia {
        +int id_asistencia
        +bool asistio
        +datetime fecha_registro
    }
    class Evaluacion {
        +int id_evaluacion
        +string nombre
    }
    class Pregunta {
        +int id_pregunta
        +text pregunta
    }
    class Respuesta {
        +int id_respuesta
        +text respuesta
        +bool es_correcta
    }
    class EvaluacionPresentada {
        +int id_presentada
        +date fecha
    }
    class Resultado {
        +int id_resultado
        +decimal puntaje
    }
    class Salud {
        +int id_salud
        +string apto
        +string restricciones
        +date fecha_examen
        +date fecha_vencimiento
    }
    class Usuario {
        +int id_usuario
    }

    Curso "1" --> "*" ProgramacionCurso
    ProgramacionCurso "*" --> "1" Usuario : instructor
    ProgramacionCurso "1" --> "*" Inscripcion
    Inscripcion "*" --> "1" Usuario : participante
    Inscripcion "1" --> "0..1" Asistencia
    Evaluacion "*" --> "1" Curso
    Evaluacion "1" --> "*" Pregunta
    Pregunta "1" --> "*" Respuesta
    EvaluacionPresentada "*" --> "1" Evaluacion
    EvaluacionPresentada "*" --> "1" Usuario
    EvaluacionPresentada "1" --> "1" Resultado
    Salud "*" --> "1" Usuario : trabajador
```

## 3. Certificación y reportería (RF-002)

```mermaid
classDiagram
    class Certificado {
        +int id_certificado
        +string codigo
        +date fecha_emision
        +date fecha_vencimiento
    }
    class ConsolidadoMensual {
        +int id_consolidado
        +int mes
        +int anio
    }
    class ConsolidadoParticipante {
        +int id_consolidado_participante
        +bool incluido
        +string motivo_exclusion
    }
    class Reporte {
        +int id_reporte
        +string tipo
        +date fecha
        +text contenido_json
    }
    class Usuario {
        +int id_usuario
    }
    class Curso {
        +int id_curso
    }

    Certificado "*" --> "1" Usuario
    Certificado "*" --> "1" Curso
    ConsolidadoMensual "1" --> "*" ConsolidadoParticipante
    ConsolidadoMensual "*" --> "1" Usuario : generado_por
    ConsolidadoParticipante "*" --> "1" Usuario
    ConsolidadoParticipante "*" --> "1" Curso
    Reporte "*" --> "1" Usuario : generado_por
```

## 4. Seguridad, equipos e incidentes (RF-005 + bonificación IoT)

```mermaid
classDiagram
    class Indumentaria {
        +int id_indumentaria
        +string nombre
        +string descripcion
    }
    class InspeccionIndumentaria {
        +int id_inspeccion
        +date fecha
        +string observaciones
        +string resultado
    }
    class CertificadoIndumentaria {
        +int id_certificado_equipo
        +date fecha_emision
        +date fecha_vencimiento
        +string estado
    }
    class Accidente {
        +int id_accidente
        +date fecha
        +string lugar
        +text descripcion
        +string estado
    }
    class TipoAccidente {
        +int id_tipo_accidente
        +string nombre
    }
    class HistorialEstadoIncidente {
        +int id_historial
        +string estado_anterior
        +string estado_nuevo
        +datetime fecha
    }
    class EvidenciaIncidente {
        +int id_evidencia
        +string nombre
        +string ruta_archivo
        +string tipo
    }
    class Usuario {
        +int id_usuario
    }

    Indumentaria "1" --> "*" InspeccionIndumentaria
    Indumentaria "1" --> "*" CertificadoIndumentaria
    InspeccionIndumentaria "*" --> "1" Usuario : inspector
    Accidente "*" --> "1" Usuario : trabajador
    Accidente "*" --> "1" TipoAccidente
    Accidente "1" --> "*" HistorialEstadoIncidente
    Accidente "1" --> "*" EvidenciaIncidente
    HistorialEstadoIncidente "*" --> "1" Usuario
```

> `TipoAccidente` incluye dos valores que no se crean a mano: *"Caída detectada por sensor IoT"* y *"Desconexión de arnés detectada por sensor IoT"*, generados automáticamente por el sensor simulado (`POST /api/iot/eventos`, ver [`docs/IOT/simulacion-iot.md`](../IOT/simulacion-iot.md)) — el `Accidente` resultante es indistinguible de uno creado manualmente, por eso no necesitó una tabla nueva.

## 5. Alertas y documentos (RF-001.7 / RF-003.6)

```mermaid
classDiagram
    class Alerta {
        +int id_alerta
        +int id_referencia
        +string mensaje
        +date fecha_vencimiento
        +string estado
        +datetime fecha_creacion
    }
    class TipoAlerta {
        +int id_tipo_alerta
        +string nombre
    }
    class Documento {
        +int id_documento
        +string nombre
        +string descripcion
        +string ruta_archivo
        +datetime fecha_subida
    }
    class Usuario {
        +int id_usuario
    }

    Alerta "*" --> "1" TipoAlerta
    Alerta "*" --> "1" Usuario
    Documento "*" --> "0..1" Usuario
```

## 6. Facturación (RF-004.2)

```mermaid
classDiagram
    class Factura {
        +int id_factura
        +date fecha
        +string numero_factura_externa
    }
    class DetalleFactura {
        +int id_detalle
        +string descripcion
        +decimal valor
    }
    class Pago {
        +int id_pago
        +date fecha
        +decimal monto
    }
    class MetodoPago {
        +int id_metodo
        +string nombre
    }
    class Usuario {
        +int id_usuario
    }

    Factura "*" --> "1" Usuario : empresa
    Factura "1" --> "*" DetalleFactura
    Factura "1" --> "*" Pago
    Pago "*" --> "1" MetodoPago
```

---

`SolicitudContacto` (formulario de contacto de la página pública) no aparece en ningún diagrama: no tiene llaves foráneas ni relaciones con el resto del modelo, es una tabla de captura de leads independiente.
