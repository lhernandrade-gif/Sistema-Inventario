CREATE TABLE bodega (
    id INT PRIMARY KEY,
    nombre TEXT NOT NULL,
    ubicacion TEXT NOT NULL
);

CREATE TABLE proveedor (
    id INT PRIMARY KEY,
    nombre TEXT NOT NULL,
    contacto TEXT NOT NULL
);

CREATE TABLE producto (
    id INT PRIMARY KEY,
    nombre TEXT NOT NULL,
    codigo_barra TEXT NOT NULL,
    precio FLOAT NOT NULL
);

CREATE TABLE producto_proveedor (
    id INT PRIMARY KEY,
    producto_id INT NOT NULL,
    proveedor_id INT NOT NULL,
    costo FLOAT NOT NULL,
    moneda TEXT NOT NULL,
    FOREIGN KEY (producto_id) REFERENCES producto (id),
    FOREIGN KEY (proveedor_id) REFERENCES proveedor (id)
);

CREATE TABLE seccion_bodega (
    id INT PRIMARY KEY,
    bodega_id INT NOT NULL,
    nombre TEXT NOT NULL,
    FOREIGN KEY (bodega_id) REFERENCES bodega (id)
);

CREATE TABLE stock (
    id INT PRIMARY KEY,
    producto_id INT NOT NULL,
    seccion_bodega_id INT NOT NULL,
    cantidad INT NOT NULL,
    FOREIGN KEY (producto_id) REFERENCES producto (id),
    FOREIGN KEY (seccion_bodega_id) REFERENCES seccion_bodega (id)
);

CREATE TABLE movimiento_stock (
    id INT PRIMARY KEY,
    tipo_movimiento ENUM(
        'ENTRADA',
        'SALIDA',
        'TRANSFERENCIA',
        'CONCILIACION'
    ) NOT NULL,
    fecha DATE NOT NULL,
    origen_bodega_id INT,
    destino_bodega_id INT,
    FOREIGN KEY (origen_bodega_id) REFERENCES bodega (id),
    FOREIGN KEY (destino_bodega_id) REFERENCES bodega (id)
);

CREATE TABLE detalle_movimiento_stock (
    id INT PRIMARY KEY,
    movimiento_id INT NOT NULL,
    stock_id INT NOT NULL,
    cantidad INT NOT NULL,
    FOREIGN KEY (movimiento_id) REFERENCES movimiento_stock (id),
    FOREIGN KEY (stock_id) REFERENCES stock (id)
);
