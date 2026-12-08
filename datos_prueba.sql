-- Datos de prueba para schema.sql.
-- Ejecutar sobre una base de datos recién creada con las tablas vacías.

START TRANSACTION;

INSERT INTO bodega (id, nombre, ubicacion, activo) VALUES
    (1, 'Bodega Central', 'Santiago, Region Metropolitana', TRUE),
    (2, 'Bodega Norte', 'Antofagasta, Region de Antofagasta', TRUE);

INSERT INTO proveedor (
    id, nombre, correo, telefono, persona_contacto, direccion, ciudad, pais, activo
) VALUES
    (1, 'Distribuidora Andina', 'ventas@andina.example', '+56 2 2345 1001', 'Camila Rojas', 'Av. Libertador 1200', 'Santiago', 'Chile', TRUE),
    (2, 'Comercial Pacifico', 'contacto@pacifico.example', '+56 2 2345 1002', 'Diego Fuentes', 'Av. Brasil 450', 'Valparaiso', 'Chile', TRUE),
    (3, 'Suministros del Norte', 'ventas@norte.example', '+56 55 234 1003', 'Valentina Soto', 'Ruta 5 Norte 800', 'Antofagasta', 'Chile', TRUE),
    (4, 'Importadora Global', 'pedidos@global.example', '+56 2 2345 1004', 'Matias Herrera', 'Camino El Parque 75', 'Miami', 'Estados Unidos', TRUE);

INSERT INTO producto (
    id, nombre, codigo_barra, marca, modelo, descripcion, precio, activo
) VALUES
    (1, 'Taladro inalambrico 18V', '7800000000001', 'Herramax', 'TX18', 'Taladro con bateria y cargador', 89990.00, TRUE),
    (2, 'Guantes de seguridad', '7800000000002', 'Protec', 'G100', 'Guantes de trabajo talla M', 5990.00, TRUE),
    (3, 'Casco de seguridad', '7800000000003', 'Protec', 'C200', 'Casco ajustable color blanco', 12990.00, TRUE),
    (4, 'Cinta metrica 5 m', '7800000000004', 'Medir', 'CM5', 'Cinta metrica con seguro', 4990.00, TRUE),
    (5, 'Linterna recargable', '7800000000005', 'Lumen', 'LR10', 'Linterna LED de uso industrial', 15990.00, TRUE),
    (6, 'Llave ajustable 10 pulgadas', '7800000000006', 'Herramax', 'LA10', 'Llave ajustable de acero', 10990.00, TRUE),
    (7, 'Gafas de proteccion', '7800000000007', 'Protec', 'GP30', 'Gafas transparentes antiimpacto', 3990.00, TRUE),
    (8, 'Extension electrica 10 m', '7800000000008', 'Electra', 'EE10', 'Extension reforzada para taller', 18990.00, TRUE),
    (9, 'Caja organizadora', '7800000000009', 'Ordena', 'CO24', 'Caja plastica con divisiones', 7990.00, TRUE),
    (10, 'Chaleco reflectante', '7800000000010', 'Protec', 'CR01', 'Chaleco reflectante talla L', 6990.00, TRUE);

INSERT INTO producto_proveedor (
    id, producto_id, proveedor_id, costo, moneda
) VALUES
    (1, 1, 1, 65000.00, 'CLP'),
    (2, 1, 4, 62.00, 'USD'),
    (3, 2, 2, 3900.00, 'CLP'),
    (4, 3, 2, 8500.00, 'CLP'),
    (5, 3, 3, 8.50, 'USD'),
    (6, 4, 1, 3100.00, 'CLP'),
    (7, 5, 4, 11.00, 'USD'),
    (8, 6, 1, 7200.00, 'CLP'),
    (9, 7, 3, 2.80, 'USD'),
    (10, 8, 4, 13.50, 'USD'),
    (11, 9, 2, 5200.00, 'CLP'),
    (12, 10, 3, 4.20, 'USD');

INSERT INTO seccion_bodega (id, bodega_id, nombre, activo) VALUES
    (1, 1, 'Recepcion', TRUE),
    (2, 1, 'Herramientas', TRUE),
    (3, 1, 'Proteccion personal', TRUE),
    (4, 1, 'Iluminacion', TRUE),
    (5, 1, 'Electricidad', TRUE),
    (6, 1, 'Despacho', TRUE),
    (7, 2, 'Recepcion', TRUE),
    (8, 2, 'Herramientas', TRUE),
    (9, 2, 'Proteccion personal', TRUE),
    (10, 2, 'Iluminacion', TRUE),
    (11, 2, 'Electricidad', TRUE),
    (12, 2, 'Despacho', TRUE);

-- Los saldos finales reflejan un saldo inicial de 10 unidades en cada caso:
-- entrada de 5 unidades para el producto 1 y salida de 3 del producto 2.
INSERT INTO stock (id, producto_id, seccion_bodega_id, cantidad) VALUES
    (1, 1, 1, 15),
    (2, 2, 7, 7),
    (3, 3, 3, 12),
    (4, 4, 2, 20),
    (5, 5, 4, 8),
    (6, 6, 8, 6),
    (7, 7, 9, 30),
    (8, 8, 5, 5),
    (9, 9, 11, 14),
    (10, 10, 12, 18);

INSERT INTO movimiento_stock (
    id, tipo_movimiento, fecha, origen_bodega_id, destino_bodega_id
) VALUES
    (1, 'ENTRADA', '2026-12-07', NULL, 1),
    (2, 'SALIDA', '2026-12-07', 2, NULL);

INSERT INTO detalle_movimiento_stock (
    id, movimiento_id, stock_id, cantidad
) VALUES
    (1, 1, 1, 5),
    (2, 2, 2, 3);

COMMIT;