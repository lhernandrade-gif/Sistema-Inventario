# Evaluación de seguridad

**Fecha:** 2026-12-07
**Alcance:** revisión estática del repositorio; no se modificó la aplicación.

Esta revisión identifica riesgos confirmados en el código, pero no es una prueba
de penetración ni valida una instalación en producción. La exposición e impacto
dependen del acceso al puesto de trabajo y de la configuración de despliegue.
Los hallazgos siguen pendientes de corrección.

| # | Severidad | Hallazgo | Evidencia | Confianza |
|---|-----------|----------|-----------|-----------|
| 1 | 🟡 MEDIUM | Los movimientos de inventario no usan clave de idempotencia. Reintentar una operación después de una respuesta incierta puede volver a modificar el stock. | `Sistema_Inventario/Aplicacion/ControladorInventario.py:62-119, 158-171, 260-309`; `schema.sql:87-107`; `Sistema_Inventario/Presentacion/VistaMovimientoStock.py:211-220` | 9/10 |
| 2 | 🟡 MEDIUM | No hay autenticación ni autorización; la aplicación inicia directamente y no comprueba identidad o permisos antes de las operaciones disponibles. | `Sistema_Inventario/Presentacion/AppInventario.py:37-62, 162-197`; `Diagramas_y_Documentacion/reglas_de_negocio.md:14-17, 148-149` | 9/10 |
| 3 | 🟡 MEDIUM | El repositorio de movimientos hereda una operación de borrado físico; eliminar la cabecera puede borrar sus detalles en cascada. | `Sistema_Inventario/Infraestructura/BaseRepositorio.py:72-84`; `Sistema_Inventario/Infraestructura/MovimientoStockRepositorio.py:9`; `schema.sql:109-118` | 9/10 |

## Detalle y mitigación recomendada

### 1. Movimientos sin clave de idempotencia

Los métodos de registro de movimientos no reciben una clave única que represente
la solicitud, y el esquema no impone unicidad para dicha clave. Si se reintenta
una operación cuyo resultado anterior quedó incierto, el reintento puede crear
otro movimiento y aplicar de nuevo el cambio de stock. La atomicidad de una
transacción no evita duplicados entre intentos separados.

**Mitigación:** generar una clave estable por operación, persistirla con una
restricción `UNIQUE` dentro de la misma transacción que registra el movimiento y
actualiza el stock, y devolver el resultado ya registrado cuando llegue la
misma clave nuevamente.

### 2. Falta de autenticación y autorización

La aplicación presenta sus funciones sin flujo de inicio de sesión ni
comprobación de permisos. Una persona con acceso a la aplicación en el puesto
puede ejecutar las operaciones que esta ofrece. La revisión no estableció una
vía de ataque remota; el riesgo depende del control de acceso al equipo y del
entorno de ejecución.

**Mitigación:** incorporar sesiones autenticadas y hacer cumplir la autorización
en la capa de aplicación para las operaciones sensibles; no depender únicamente
de ocultar o deshabilitar controles visuales.

### 3. Borrado físico del historial de movimientos

`MovimientoStockRepositorio` hereda `eliminar(id)` de `BaseRepositorio`. El
esquema permite que eliminar un movimiento elimine también sus detalles en
cascada. No se encontró un flujo de borrado desde la interfaz, por lo que la
evidencia confirma una capacidad del repositorio, no una ruta de usuario
demostrada.

**Mitigación:** impedir el borrado físico del historial o permitir excepciones
solo mediante un proceso explícitamente autorizado y auditable.

## Aspectos no confirmados

El repositorio no permite determinar si las conexiones MySQL atraviesan una red
no confiable, si están protegidas con TLS, ni qué controles de acceso aplican
el servidor y el puesto de trabajo. Deben verificarse en el entorno de
despliegue antes de evaluar esos aspectos como vulnerabilidades confirmadas.
