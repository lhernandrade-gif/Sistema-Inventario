# Reglas de negocio y decisiones asumidas

**Proyecto:** Sistema de Control de Inventario para Bodegas  
**Revisión:** 7 de diciembre de 2026

## Propósito y alcance

Este documento conserva las decisiones funcionales confirmadas durante el
desarrollo y explicita las reglas que se aplicaron en las capas de Dominio y
Aplicación. No sustituye a la matriz de requerimientos ni al backlog: cuando una
regla se deriva del comportamiento actual del código y no de una decisión
confirmada, se identifica como tal.

La decisión de alcance del proyecto es cubrir los sprints 1–4, incluidos
usuarios, autenticación, permisos granulares e informes. Esas capacidades no
están implementadas en la aplicación actual y, por tanto, este documento no
presupone políticas de roles, autorización ni contenido de informes.

## Catálogo de productos

- Cada producto tiene nombre, código de barras y precio. Marca, modelo y
  descripción son opcionales.
- Nombre y código de barras no pueden estar vacíos. El precio no puede ser
  negativo. Los límites de longitud se validan en Aplicación y el precio se
  persiste con precisión decimal.
- El precio de producto se registra en CLP.
- Los códigos ingresados se recortan. Un código UPC-A de 12 dígitos se
  normaliza agregando un cero inicial para representarlo como EAN-13. Al buscar,
  se consideran equivalentes el EAN-13 que empieza en cero y el UPC-A sin ese
  cero.
- La restricción de unicidad del esquema se aplica al código guardado. Si la
  búsqueda de equivalencias encuentra más de un registro, el sistema informa
  una colisión; no elige uno arbitrariamente.
- La validación actual no comprueba el dígito de control ni restringe el código
  a una familia o longitud concreta, salvo la normalización UPC-A descrita.
- La consulta por código busca primero en el catálogo local. Si no encuentra
  coincidencia, consulta UPCitemDB y devuelve una sugerencia de datos; esa
  respuesta externa no crea ni guarda automáticamente un producto. Si el
  proveedor externo falla o devuelve un resultado ambiguo, se comunica el error.
- La baja de producto es lógica. Solo se permite si no hay stock con cantidad
  mayor que cero en ninguna sección. Los productos inactivos se excluyen de los
  listados normales y pueden incluirse explícitamente o reactivarse.

## Proveedores y costos de compra

- El nombre y el correo son obligatorios; teléfono y persona de contacto son
  opcionales. La validación actual requiere texto no vacío para nombre y correo,
  pero no comprueba que el correo tenga formato de dirección electrónica.
- En las decisiones confirmadas también se incluyó la dirección como dato
  opcional del proveedor. Se recorta, una cadena vacía se trata como `None` y
  admite hasta 255 caracteres.
- Ciudad y país son opcionales para permitir proveedores locales o extranjeros.
  Se recortan, las cadenas vacías se guardan como `None`, y admiten hasta 150
  y 100 caracteres respectivamente.
- El nombre de proveedor es único según el índice del esquema, también frente a
  proveedores inactivos. La baja es lógica; los proveedores inactivos pueden
  consultarse/reactivarse, pero no se ofrecen por defecto.
- Un producto puede asociarse una vez con cada proveedor. La asociación guarda
  el costo informado y su código de moneda. El costo no puede ser negativo.
- El costo asociado corresponde a la moneda del proveedor; el precio del
  producto permanece expresado en CLP. Calcular una cotización no actualiza el
  precio del producto.
- Las cotizaciones consideran solo proveedores activos. Se conserva la
  asociación con un proveedor inactivo, pero se omite de la comparación hasta
  que este se reactive.
- Los resultados se presentan por proveedor. Si falla la conversión de una
  cotización, ese resultado incluye su error y los demás proveedores se siguen
  procesando; no se sustituye el error por una tasa estimada o guardada.
- La conversión admitida actualmente es desde USD, EUR, CNY, GBP, BRL o ARS
  hacia CLP; una moneda igual a la moneda de destino no requiere consulta. Para
  convertir se usa Frankfurter, sin clave ni reintentos, con timeout de cinco
  segundos. Los montos se calculan con `Decimal` y el resultado en CLP se
  redondea al entero más cercano con regla `ROUND_HALF_UP`.

## Bodegas y secciones

- Nombre y ubicación de bodega son obligatorios. El nombre de bodega es único
  globalmente según el esquema, incluso si la bodega está inactiva.
- Una sección pertenece a una única bodega; esa relación no se puede cambiar al
  actualizarla. Solo se edita el nombre. El nombre de sección es único dentro
  de su bodega, también entre secciones inactivas.
- Para crear una sección, la bodega debe existir y estar activa.
- El sistema no modela pasillo, estante, coordenadas ni otra clave de ubicación
  física. No impide que dos secciones representen el mismo lugar físico.
- La baja de una bodega es lógica y también inactiva todas sus secciones. Solo
  se permite si ninguna de ellas contiene stock con cantidad mayor que cero.
  Las referencias e historial no impiden la baja lógica.
- La baja de una sección es lógica. Solo se permite si su stock no tiene
  cantidad positiva; el historial no es impedimento. Las secciones inactivas se
  ocultan por defecto y se pueden consultar/reactivar explícitamente.
- La reactivación de una sección requiere que su bodega esté activa. El
  comportamiento actual reactiva una bodega sin reactivar automáticamente sus
  secciones; cada sección debe reactivarse por separado.

## Stock y movimientos

- El stock se lleva por combinación de producto y sección; solo hay un saldo
  para cada combinación. El sistema permite conservar un registro de stock con
  cantidad cero.
- Las consultas de stock pueden filtrarse por producto, bodega o sección.
  Productos, bodegas y secciones inactivos se excluyen por defecto y se incluyen
  solo si se solicita expresamente.
- Para registrar movimientos, la bodega, la sección y el producto deben existir
  y estar activos. Cada sección indicada debe pertenecer a la bodega indicada.
- Las cantidades de entrada, salida y transferencia deben ser enteros
  estrictamente positivos. La cantidad de una conciliación es el conteo físico:
  debe ser un entero no negativo y puede ser cero.
- Una entrada crea el saldo si todavía no existe o aumenta el saldo existente.
- Una salida requiere un registro de stock existente y saldo suficiente; no se
  permite que el saldo resulte negativo.
- Una transferencia mueve la cantidad indicada entre secciones específicas de
  dos bodegas distintas. Descuenta el origen y aumenta o crea el saldo del
  destino. Se registran detalles para ambos lados.
- Una conciliación reemplaza el saldo actual por la cantidad física contada;
  no representa una diferencia incremental. Un conteo de cero deja el saldo en
  cero y se permite aunque aún exista historial.
- No se admiten líneas repetidas para el mismo producto y sección dentro de un
  movimiento. En transferencias, tampoco se repiten productos en una misma
  sección de origen o destino.
- El encabezado y los cambios de stock y detalles de un movimiento se guardan
  en una sola transacción: si falla una parte, la operación completa se revierte.
- Los detalles guardan cantidades positivas para entradas, salidas y cada lado
  de una transferencia. En conciliaciones guardan el conteo físico, incluido
  cero.
- Los encabezados usan bodega destino para entradas, bodega origen para salidas,
  ambas para transferencias y ninguna para conciliaciones.

## Validaciones compartidas

- Los identificadores usados por las operaciones deben ser enteros positivos;
  `True` y `False` no se aceptan como identificadores ni como cantidades.
- Los campos de texto obligatorios se recortan y no pueden quedar vacíos. Los
  campos opcionales se recortan y una cadena vacía se trata como `None`.
- Las actualizaciones de productos, proveedores y bodegas aceptan cambios
  parciales en Aplicación; las secciones solo admiten cambio de nombre.
- Los errores de validación o persistencia se propagan para que la capa que
  presenta la operación pueda informar el fallo. No se debe mostrar éxito
  cuando la operación no se completó.

## Límites y puntos que requieren decisión posterior

- Las ventanas actuales ofrecen registros de producto, proveedor, bodega y
  sección, movimientos sencillos de una línea, transferencias de una línea y
  consulta de stock. La lógica de Aplicación admite listas de líneas para
  movimientos, pero aún no hay formularios de interfaz para capturar lotes.
- **Pendiente de UX — prioridad baja:** la vista de producto ya permite asociar
  productos y proveedores, pero ambos se eligen en comboboxes que cargan todos
  los productos activos y proveedores activos. Al crecer el catálogo y la
  variedad de stock, especialmente la cantidad de productos, estos listados
  dejarán de ser prácticos. Conviene sustituirlos por campos de búsqueda,
  autocompletado u otro selector compacto que permita encontrar el elemento sin
  desplegar listas extensas.
- Las bases existentes deben agregar manualmente
  `proveedor.direccion VARCHAR(255) NULL`,
  `proveedor.ciudad VARCHAR(150) NULL` y
  `proveedor.pais VARCHAR(100) NULL`; `CREATE TABLE IF NOT EXISTS` no migra
  estas columnas.
- Usuarios, autenticación, permisos e informes pertenecen al alcance decidido
  del proyecto (sprints 1–4), pero no están implementados en el código actual.
- No existe un flujo de presentación o controlador para borrar movimientos.
  Sin embargo, la infraestructura expone operaciones CRUD genéricas y el
  esquema permite eliminar físicamente un encabezado de movimiento, con
  eliminación en cascada de sus detalles. Por ello, el historial no está
  garantizado como inmutable ante llamadas directas de infraestructura.
- `schema.sql` crea tablas si no existen, pero no migra una base ya creada.
  Los cambios de esquema requeridos por esta versión deben aplicarse
  manualmente a instalaciones existentes.

## Referencias de implementación

- [ControladorProducto](../Sistema_Inventario/Aplicacion/ControladorProducto.py)
- [ControladorProveedor](../Sistema_Inventario/Aplicacion/ControladorProveedor.py)
- [ControladorBodega](../Sistema_Inventario/Aplicacion/ControladorBodega.py)
- [ControladorInventario](../Sistema_Inventario/Aplicacion/ControladorInventario.py)
- [Esquema de base de datos](../schema.sql)
