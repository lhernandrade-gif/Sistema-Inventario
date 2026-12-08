-- Esquema de base de datos del Sistema de Control de Inventario.
-- Derivado del diagrama de clases UML.

CREATE TABLE IF NOT EXISTS usuario (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    nombre VARCHAR(150) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_usuario_nombre (nombre)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS bodega (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    nombre VARCHAR(150) NOT NULL,
    ubicacion VARCHAR(255) NOT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (id),
    UNIQUE KEY uq_bodega_nombre (nombre)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- CREATE TABLE IF NOT EXISTS no altera tablas existentes: agregar manualmente
-- `activo` a bodega, seccion_bodega y producto, adaptar proveedor al esquema
-- de datos de contacto indicado abajo (incluidas `direccion`, `ciudad` y `pais`)
-- y permitir cantidad cero en detalles de conciliación antes de usar esta
-- versión.
CREATE TABLE IF NOT EXISTS proveedor (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    nombre VARCHAR(150) NOT NULL,
    correo VARCHAR(255) NOT NULL,
    telefono VARCHAR(32) NULL,
    persona_contacto VARCHAR(150) NULL,
    direccion VARCHAR(255) NULL,
    ciudad VARCHAR(150) NULL,
    pais VARCHAR(100) NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (id),
    UNIQUE KEY uq_proveedor_nombre (nombre)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS producto (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    nombre VARCHAR(150) NOT NULL,
    codigo_barra VARCHAR(100) NOT NULL,
    marca VARCHAR(64) NULL,
    modelo VARCHAR(32) NULL,
    descripcion VARCHAR(515) NULL,
    precio DECIMAL(15, 2) NOT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (id),
    UNIQUE KEY uq_producto_codigo_barra (codigo_barra),
    CONSTRAINT chk_producto_precio CHECK (precio >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS producto_proveedor (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    producto_id INT UNSIGNED NOT NULL,
    proveedor_id INT UNSIGNED NOT NULL,
    costo DECIMAL(15, 2) NOT NULL,
    moneda VARCHAR(10) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_producto_proveedor (producto_id, proveedor_id),
    CONSTRAINT fk_producto_proveedor_producto
        FOREIGN KEY (producto_id) REFERENCES producto (id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_producto_proveedor_proveedor
        FOREIGN KEY (proveedor_id) REFERENCES proveedor (id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_producto_proveedor_costo CHECK (costo >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS seccion_bodega (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    bodega_id INT UNSIGNED NOT NULL,
    nombre VARCHAR(150) NOT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (id),
    UNIQUE KEY uq_seccion_bodega (bodega_id, nombre),
    CONSTRAINT fk_seccion_bodega_bodega
        FOREIGN KEY (bodega_id) REFERENCES bodega (id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS stock (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    producto_id INT UNSIGNED NOT NULL,
    seccion_bodega_id INT UNSIGNED NOT NULL,
    cantidad INT UNSIGNED NOT NULL DEFAULT 0,
    PRIMARY KEY (id),
    UNIQUE KEY uq_stock_producto_seccion (producto_id, seccion_bodega_id),
    CONSTRAINT fk_stock_producto
        FOREIGN KEY (producto_id) REFERENCES producto (id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_stock_seccion_bodega
        FOREIGN KEY (seccion_bodega_id) REFERENCES seccion_bodega (id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS movimiento_stock (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    tipo_movimiento ENUM(
        'ENTRADA',
        'SALIDA',
        'TRANSFERENCIA',
        'CONCILIACION'
    ) NOT NULL,
    fecha DATE NOT NULL,
    origen_bodega_id INT UNSIGNED NULL,
    destino_bodega_id INT UNSIGNED NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_movimiento_stock_origen
        FOREIGN KEY (origen_bodega_id) REFERENCES bodega (id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_movimiento_stock_destino
        FOREIGN KEY (destino_bodega_id) REFERENCES bodega (id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    KEY idx_movimiento_stock_tipo (tipo_movimiento),
    KEY idx_movimiento_stock_fecha (fecha)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS detalle_movimiento_stock (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    movimiento_id INT UNSIGNED NOT NULL,
    stock_id INT UNSIGNED NOT NULL,
    cantidad INT UNSIGNED NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_detalle_movimiento_stock (movimiento_id, stock_id),
    CONSTRAINT fk_detalle_movimiento_stock_movimiento
        FOREIGN KEY (movimiento_id) REFERENCES movimiento_stock (id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_detalle_movimiento_stock_stock
        FOREIGN KEY (stock_id) REFERENCES stock (id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_detalle_movimiento_cantidad CHECK (cantidad >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
