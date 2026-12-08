-- Datos de prueba para schema.sql.
-- Ejecutar sobre una base de datos recién creada con las tablas vacías.

START TRANSACTION;

INSERT INTO bodega (id, nombre, ubicacion, activo) VALUES
    (1, 'Bodega Central', 'Santiago, Region Metropolitana', TRUE),
    (2, 'Bodega Norte', 'Antofagasta, Region de Antofagasta', TRUE);

INSERT INTO proveedor (
    id, nombre, correo, telefono, persona_contacto, direccion, ciudad, pais, activo
) VALUES
    (1, 'Andes Componentes Electronicos', 'ventas@andescomponentes.example', '+56 2 2345 1001', 'Camila Rojas', 'Av. Libertador 1200', 'Santiago', 'Chile', TRUE),
    (2, 'Distribuidora PC Master', 'contacto@pcmaster.example', '+56 2 2345 1002', 'Diego Fuentes', 'Av. Brasil 450', 'Valparaiso', 'Chile', TRUE),
    (3, 'Importadora Silicon Chile', 'ventas@siliconchile.example', '+56 55 234 1003', 'Valentina Soto', 'Ruta 5 Norte 800', 'Antofagasta', 'Chile', TRUE),
    (4, 'TechSource Global', 'pedidos@techsource.example', '+56 2 2345 1004', 'Matias Herrera', 'Camino El Parque 75', 'Miami', 'Estados Unidos', TRUE);

INSERT INTO producto (
    id, nombre, codigo_barra, marca, modelo, descripcion, precio, activo
) VALUES
    (1, 'Memoria RAM DDR5 16 GB', '7800000000001', 'Kingston', 'KF560C36', 'Memoria Fury Beast DDR5 6000 MHz de 16 GB', 54990.00, TRUE),
    (2, 'Procesador AMD Ryzen 5 7600', '7800000000002', 'AMD', '100-100001015BOX', 'Procesador AM5 de 6 nucleos con graficos integrados', 219990.00, TRUE),
    (3, 'Tarjeta grafica GeForce RTX 4060', '7800000000003', 'NVIDIA', 'RTX4060-8G', 'Tarjeta grafica con 8 GB de memoria GDDR6', 389990.00, TRUE),
    (4, 'Placa madre MSI PRO B650M-A', '7800000000004', 'MSI', 'PRO-B650M-A', 'Placa madre AM5 con soporte para memoria DDR5', 159990.00, TRUE),
    (5, 'Gabinete Corsair 4000D Airflow', '7800000000005', 'Corsair', 'CC-9011200-WW', 'Gabinete ATX con panel frontal de alto flujo de aire', 89990.00, TRUE),
    (6, 'SSD NVMe Samsung 990 EVO 1 TB', '7800000000006', 'Samsung', 'MZ-V9E1T0B', 'Unidad SSD M.2 NVMe PCIe de 1 TB', 89990.00, TRUE),
    (7, 'Fuente de poder Corsair RM750e', '7800000000007', 'Corsair', 'CP-9020262', 'Fuente modular 750 W con certificacion 80 PLUS Gold', 129990.00, TRUE),
    (8, 'Disipador DeepCool AK400', '7800000000008', 'DeepCool', 'R-AK400-BKNNMN-G-1', 'Disipador por aire para procesador con ventilador de 120 mm', 34990.00, TRUE),
    (9, 'Procesador Intel Core i5-14400F', '7800000000009', 'Intel', 'BX8071514400F', 'Procesador LGA1700 de 10 nucleos sin graficos integrados', 249990.00, TRUE),
    (10, 'Pasta termica Arctic MX-6', '7800000000010', 'Arctic', 'ACTCP00080A', 'Pasta termica para procesadores y disipadores', 7990.00, TRUE);

INSERT INTO producto_proveedor (
    id, producto_id, proveedor_id, costo, moneda
) VALUES
    (1, 1, 1, 42000.00, 'CLP'),
    (2, 1, 4, 39.00, 'USD'),
    (3, 2, 2, 175000.00, 'CLP'),
    (4, 3, 2, 310000.00, 'CLP'),
    (5, 3, 3, 285.00, 'USD'),
    (6, 4, 1, 122000.00, 'CLP'),
    (7, 5, 4, 57.00, 'USD'),
    (8, 6, 1, 71000.00, 'CLP'),
    (9, 7, 3, 95.00, 'USD'),
    (10, 8, 4, 25.00, 'USD'),
    (11, 9, 2, 198000.00, 'CLP'),
    (12, 10, 3, 4.00, 'USD');

INSERT INTO seccion_bodega (id, bodega_id, nombre, activo) VALUES
    (1, 1, 'Recepcion', TRUE),
    (2, 1, 'Procesadores y placas madre', TRUE),
    (3, 1, 'Memoria y almacenamiento', TRUE),
    (4, 1, 'Tarjetas graficas', TRUE),
    (5, 1, 'Gabinetes y refrigeracion', TRUE),
    (6, 1, 'Fuentes y accesorios', TRUE),
    (7, 2, 'Recepcion', TRUE),
    (8, 2, 'Procesadores y placas madre', TRUE),
    (9, 2, 'Memoria y almacenamiento', TRUE),
    (10, 2, 'Tarjetas graficas', TRUE),
    (11, 2, 'Gabinetes y refrigeracion', TRUE),
    (12, 2, 'Fuentes y accesorios', TRUE);

-- Los productos 1 y 2 parten de 10 unidades: entrada de 5 para el producto 1
-- y salida de 3 del producto 2.
INSERT INTO stock (id, producto_id, seccion_bodega_id, cantidad) VALUES
    (1, 1, 3, 15),
    (2, 2, 8, 7),
    (3, 3, 4, 12),
    (4, 4, 2, 20),
    (5, 5, 11, 8),
    (6, 6, 9, 6),
    (7, 7, 12, 30),
    (8, 8, 5, 5),
    (9, 9, 8, 14),
    (10, 10, 6, 18);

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