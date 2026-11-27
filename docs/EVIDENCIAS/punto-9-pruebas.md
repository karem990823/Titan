
# Punto 9 - Ejecución y validación de pruebas

## 1. Objetivo

Verificar el funcionamiento del sistema TITAN mediante pruebas automatizadas de backend y pruebas de extremo a extremo (E2E).

## 2. Pruebas de backend

Se ejecutaron las pruebas automatizadas utilizando Pytest desde la carpeta `be`.

**Comando utilizado:**

```bash
python -m pytest
```

**Resultados:**

- Pruebas ejecutadas: 14.
- Pruebas aprobadas: 14.
- Pruebas fallidas: 0.
- Cobertura obtenida: 36.92 %.
- Cobertura mínima requerida: 32 %.

**Estado:** Todas las pruebas fueron aprobadas.

## 3. Pruebas E2E

Se ejecutaron las pruebas de extremo a extremo utilizando Playwright desde la carpeta `e2e`.

**Comando utilizado:**

```bash
pnpm test
```

**Resultados:**

- Pruebas ejecutadas: 6.
- Pruebas aprobadas: 6.
- Pruebas fallidas: 0.

Se verificaron las siguientes funcionalidades:

1. Consulta de certificados de trabajadores.
2. Consulta de certificados mediante documento.
3. Mensaje cuando no existen certificados.
4. Inicio de sesión de empresa y acceso al panel.
5. Visualización de mensajes sin certificados.
6. Registro de un nuevo trabajador y aparición en el listado.

**Estado:** Todas las pruebas fueron aprobadas.

## 4. Evidencias

Se adjuntan capturas de pantalla que demuestran la ejecución correcta de las pruebas de backend y E2E.

## 5. Observaciones

Durante la ejecución de las pruebas de backend se presentaron algunas advertencias relacionadas con funciones y configuraciones obsoletas. Estas advertencias no impidieron la ejecución ni afectaron los resultados.

## 6. Registro de defectos

Durante la ejecución final de las pruebas no se identificaron defectos funcionales.

| ID | Descripción | Severidad | Estado |
|---|---|---|---|
| - | No se encontraron defectos funcionales | - | Sin defectos pendientes |

Las advertencias de obsolescencia presentadas durante las pruebas de backend no afectaron su ejecución.

## 7. Conclusión

Las pruebas permitieron comprobar el funcionamiento de las funcionalidades evaluadas del sistema TITAN. Se aprobaron las 14 pruebas de backend y las 6 pruebas E2E, para un total de 20 pruebas exitosas. Además, la cobertura del backend superó el porcentaje mínimo establecido.

Por lo tanto, las pruebas ejecutadas finalizaron satisfactoriamente.
