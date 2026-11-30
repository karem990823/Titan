# Diagrama de Arquitectura — TITAN

Arquitectura **Cliente–Servidor de 3 capas** (presentación, lógica y datos), con el backend organizado por capas internas (Routes → Controllers → Models/Schemas) y todo desplegado con Docker Compose.

## 1. Vista general de capas

```mermaid
flowchart TB
    U["Usuario<br/>Participante · Empresa · Instructor · Administrador"] --> FE

    subgraph C3["Capa 3 · Cliente"]
        FE["Frontend<br/>React 19 + TypeScript + Vite<br/>Nginx :5173"]
    end

    subgraph C2["Capa 2 · Servidor"]
        direction TB
        MW["Middleware<br/>CORS + manejo de errores"]
        R["Routes<br/>(endpoints /api/...)"]
        C["Controllers<br/>(lógica de negocio)"]
        S["Schemas Pydantic<br/>(validación)"]
        M["Models SQLAlchemy<br/>(ORM)"]
        SEC["Seguridad<br/>JWT + bcrypt + rate limit"]
        MW --> R --> C
        R --> S
        C --> M
        R -.-> SEC
    end

    subgraph C1["Capa 1 · Datos"]
        DB[("MySQL 8.4<br/>:3306")]
        UP[("Volumen uploads<br/>documentos y evidencias")]
    end

    FE -- "HTTP/JSON + Bearer token" --> MW
    M -- "SQL (PyMySQL)" --> DB
    C -- "archivos" --> UP
    C -- "SMTP" --> MAIL["Servidor de correo"]
```

## 2. Despliegue con Docker Compose

```mermaid
flowchart LR
    Host["Navegador<br/>(host)"] -->|":5173"| fe
    Host -->|":8000 (Swagger /docs)"| be

    subgraph titan_public["red titan_public"]
        fe["fe · React + Nginx"]
        be["be · FastAPI + Uvicorn"]
    end

    subgraph titan_internal["red titan_internal (internal: true)"]
        be2["be"]
        db[("db · MySQL 8.4")]
    end

    fe --> be
    be --- be2
    be2 -->|"SQL"| db
    db --- vol[("titan_db_data")]
    be --- up[("titan_uploads")]
```

`fe` nunca se une a la red interna, por eso no tiene ruta de red hacia la base de datos. Solo `be` puede alcanzar `db`.

## 3. Flujo de una petición (ejemplo: inscribir un participante)

```mermaid
sequenceDiagram
    actor E as Empresa
    participant FE as Frontend
    participant R as Route /api/inscripciones
    participant D as deps (JWT + rol)
    participant C as Controller
    participant DB as MySQL

    E->>FE: Inscribir trabajador
    FE->>R: POST /api/inscripciones/{id_programacion} + Bearer token
    R->>D: validar token y rol
    D-->>R: usuario autenticado
    R->>C: inscribir_participante()
    C->>DB: verificar cupos, duplicado, aptitud, reentrenamiento
    DB-->>C: datos
    C->>DB: INSERT inscripción
    C-->>R: resultado
    R-->>FE: 200 {success, message, data}
    FE-->>E: Mensaje de confirmación
```

## 4. Justificación (formaciones previas)
- **Separación de responsabilidades:** cada capa y cada carpeta del backend tiene una sola función.
- **Seguridad por capas:** JWT con expiración, contraseñas con bcrypt, límite de intentos de login y control de acceso por rol.
- **Aislamiento de red:** la base de datos solo es accesible desde el backend.
- **Reproducibilidad:** todo el stack se levanta con `./scripts/start.sh`.

> Para ver los diagramas: GitHub renderiza Mermaid automáticamente, y en VS Code se ve con la extensión *Markdown Preview Mermaid Support*.