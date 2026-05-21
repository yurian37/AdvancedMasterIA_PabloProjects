-- Ejercicio final Modulo 2 - Grupo 3
-- Integrantes: Franco Villarreal, Jose Baro, Tomás Lacasa, Pablo Valenciano

-- CREATE DATABASE spotify;
USE spotify;

-- SET SESSION sql_mode = (SELECT REPLACE(@@sql_mode, 'ONLY_FULL_GROUP_BY', ''));
-- SET sql_mode = 'ONLY_FULL_GROUP_BY';

-- 1. Top 5 artistas más populares de Junio 2020.

SELECT 
	a.nombre as artista_nombre, MAX(popularidad) over (partition by e.artista_id) as max_popularity
FROM
    estadisticas e
        INNER JOIN
    artistas a ON e.artista_id = a.artista_id WHERE MONTH(e.fecha) = 6 ORDER BY max_popularity DESC LIMIT 5;
    
-- 2. Top 5 artistas menos populares de Junio 2020.

SELECT 
	a.nombre as artista_nombre, MIN(popularidad) over (partition by e.artista_id) as min_popularity
FROM
    estadisticas e
        INNER JOIN
    artistas a ON e.artista_id = a.artista_id WHERE MONTH(e.fecha) = 6 ORDER BY min_popularity ASC LIMIT 5;
    
-- 3. Artista con más seguidores.

SELECT 
    a.nombre, e.seguidores
FROM
    estadisticas e
        INNER JOIN
    artistas a ON a.artista_id = e.artista_id
        INNER JOIN
    (SELECT 
        artista_id, MAX(fecha) AS ultima_fecha
    FROM
        estadisticas
    GROUP BY artista_id) s ON e.artista_id = s.artista_id
        AND e.fecha = s.ultima_fecha
ORDER BY e.seguidores DESC
LIMIT 1;

-- 4. Artista con menos seguidores.

SELECT 
    a.nombre, e.seguidores
FROM
    estadisticas e
        INNER JOIN
    artistas a ON a.artista_id = e.artista_id
        INNER JOIN
    (SELECT 
        artista_id, MAX(fecha) AS ultima_fecha
    FROM
        estadisticas
    GROUP BY artista_id) s ON e.artista_id = s.artista_id
        AND e.fecha = s.ultima_fecha
ORDER BY e.seguidores ASC
LIMIT 1;

-- 5. Asignar tipo de artista según rangos de seguidores (Platinum > 10kk Gold >1kk, Silver >100k <1kk, Bronze < 100k )

SELECT 
    a.nombre,
    e.seguidores,
    CASE
        WHEN e.seguidores >= 10E6 THEN 'PLATINUM'
        WHEN
            e.seguidores < 10E6
                AND e.seguidores >= 1E6
        THEN
            'GOLD'
        WHEN
            e.seguidores < 1E6
                AND e.seguidores >= 1E5
        THEN
            'SILVER'
        ELSE 'BRONZE'
    END AS rango
FROM
    estadisticas e
        INNER JOIN
    artistas a ON a.artista_id = e.artista_id
        INNER JOIN
    (SELECT 
        artista_id, MAX(fecha) AS ultima_fecha
    FROM
        estadisticas
    GROUP BY artista_id) s ON e.artista_id = s.artista_id
        AND e.fecha = s.ultima_fecha;

-- 6. Contar cantidad de artistas por los rangos anteriores (5.)

SELECT 
    CASE
        WHEN e.seguidores >= 10E6 THEN 'PLATINUM'
        WHEN
            e.seguidores < 10E6
                AND e.seguidores >= 1E6
        THEN
            'GOLD'
        WHEN
            e.seguidores < 1E6
                AND e.seguidores >= 1E5
        THEN
            'SILVER'
        ELSE 'BRONZE'
    END AS rango,
    COUNT(*) AS total_artistas
FROM
    estadisticas e
        INNER JOIN
    artistas a ON a.artista_id = e.artista_id
        INNER JOIN
    (SELECT 
        artista_id, MAX(fecha) AS ultima_fecha
    FROM
        estadisticas
    GROUP BY artista_id) s ON e.artista_id = s.artista_id
        AND e.fecha = s.ultima_fecha
GROUP BY rango;

-- 7. Promedio de popularidad por artista y trimestre

SELECT 
    QUARTER(e.fecha) AS Q,
    a.nombre AS artista_nombre,
    AVG(e.popularidad) AS avg_pop
FROM
    estadisticas e
        INNER JOIN
    artistas a ON e.artista_id = a.artista_id
GROUP BY artista_nombre , Q
ORDER BY avg_pop DESC;

-- 8. Promedio de seguidores por artista y trimestre

SELECT 
    QUARTER(e.fecha) AS Q,
    a.nombre AS artista_nombre,
    ROUND(AVG(e.seguidores), 2) AS avg_seg
FROM
    estadisticas e
        INNER JOIN
    artistas a ON e.artista_id = a.artista_id
GROUP BY artista_nombre , Q
ORDER BY avg_seg DESC;

-- 9. Cuando fueron los picos de popularidad mas alto de cada artista y obtener la fecha

SELECT 
    a.nombre, e.fecha, e.popularidad
FROM
    estadisticas e
        INNER JOIN
    artistas a ON a.artista_id = e.artista_id
        INNER JOIN
    (SELECT 
        artista_id, MAX(popularidad) AS Maxima_Popularidad
    FROM
        estadisticas
    GROUP BY artista_id) sub ON e.artista_id = sub.artista_id
        AND e.popularidad = sub.Maxima_Popularidad
GROUP BY a.nombre , e.fecha , e.popularidad
ORDER BY e.popularidad DESC , e.fecha DESC;


-- 10. Cuando sucedieron los picos de popularidad mas baja de cada artista y obtener la fecha

SELECT 
    a.nombre, e.fecha, e.popularidad
FROM
    estadisticas e
        INNER JOIN
    artistas a ON a.artista_id = e.artista_id
        INNER JOIN
    (SELECT 
        artista_id, MIN(popularidad) AS Minima_Popularidad
    FROM
        estadisticas
    GROUP BY artista_id) sub ON e.artista_id = sub.artista_id
        AND e.popularidad = sub.Minima_Popularidad
GROUP BY a.nombre , e.fecha , e.popularidad
ORDER BY e.popularidad DESC , e.fecha DESC;

-- 11. Diferencia de popularidad entre lo min y max por artista

SELECT 
    a.nombre,
    MAX(e.popularidad) - MIN(e.popularidad) AS cambio_popularidad
FROM
    artistas a
        JOIN
    estadisticas e ON a.artista_id = e.artista_id
GROUP BY a.artista_id , a.nombre
ORDER BY cambio_popularidad DESC;

-- 12. Diferencia de seguidores entre lo min y max por artista

SELECT 
    a.nombre,
    MAX(e.seguidores) - MIN(e.seguidores) AS cambio_seguidores
FROM
    artistas a
        JOIN
    estadisticas e ON a.artista_id = e.artista_id
GROUP BY a.artista_id , a.nombre
ORDER BY cambio_seguidores DESC;


-- 13. Crecimiento por fecha en seguidores y si es el primero poner null

SELECT
  a.nombre,
  e.fecha,
  e.seguidores,
  e.seguidores - LAG(e.seguidores) OVER (PARTITION BY e.artista_id ORDER BY e.fecha) AS cambio_seguidores
FROM
  estadisticas e
INNER JOIN artistas a ON e.artista_id = a.artista_id
ORDER BY
  a.nombre,
  e.fecha;
  
-- 14. Crecimiento de seguidores desde la primera a ultima fecha
  
SELECT nombre, sum(cambio_seguidores) as Cambio_total_de_seguidores
FROM (
	SELECT a.nombre, e.fecha, e.seguidores,
		e.seguidores - LAG(e.seguidores) OVER (PARTITION BY e.artista_id ORDER BY e.fecha) AS cambio_seguidores
	FROM estadisticas e
	INNER JOIN artistas a ON e.artista_id = a.artista_id) sub
GROUP BY nombre ORDER BY Cambio_total_de_seguidores DESC;
    
-- 15. Aumento o decrecimiento popularidad por fecha en cada artista

SELECT
  a.nombre,
  e.fecha,
  e.popularidad,
  COALESCE(e.popularidad - LAG(e.popularidad) OVER (PARTITION BY e.artista_id ORDER BY e.fecha), 0) AS cambio_popularidad
FROM
  estadisticas e
INNER JOIN artistas a ON e.artista_id = a.artista_id
ORDER BY
  a.nombre,
  e.fecha;

-- 16. Cantidad de registros por dia

SELECT 
    fecha, COUNT(*) AS total_registros
FROM
    estadisticas
GROUP BY fecha
ORDER BY fecha;
  
-- 17. Cantidad de registros por persona

SELECT 
    a.nombre, COUNT(*) AS total_registros
FROM
    estadisticas e
        INNER JOIN
    artistas a ON a.artista_id = e.artista_id
GROUP BY a.nombre
ORDER BY a.nombre;
  
-- 18. Cantidad de veces que el artista logro una popularidad > 90

SELECT 
    a.nombre, COUNT(*) AS total_registros
FROM
    estadisticas e
        INNER JOIN
    artistas a ON a.artista_id = e.artista_id
WHERE
    e.popularidad > 90
GROUP BY a.nombre
ORDER BY a.nombre;
  
-- 19. Artistas que alcanzaron una popularidad promedio mayor a 90

SELECT 
    a.nombre, AVG(e.popularidad) AS promedio_popularidad
FROM
    estadisticas e
        INNER JOIN
    artistas a ON a.artista_id = e.artista_id
GROUP BY a.nombre
HAVING promedio_popularidad > 90
ORDER BY promedio_popularidad DESC;

-- 20. Agrupados por cantidad de favoritismo

SELECT 
    a.nombre,
    CASE
        WHEN e.popularidad > 90 THEN 'Excelente'
        WHEN e.popularidad > 70 THEN 'Bueno'
        WHEN e.popularidad > 50 THEN 'Pasable'
        ELSE 'Malo'
    END AS Indice_Popularidad
FROM
    estadisticas e
        INNER JOIN
    artistas a ON a.artista_id = e.artista_id
GROUP BY a.nombre , Indice_Popularidad
ORDER BY a.nombre;
  
-- 21. Crecimiento de popularidad desde la primera a ultima fecha

SELECT nombre, sum(cambio_popularidad) as Cambio_total_de_popularidad
FROM (
    SELECT a.nombre, e.fecha, e.popularidad,
        e.popularidad - LAG(e.popularidad) OVER (PARTITION BY e.artista_id ORDER BY e.fecha) AS cambio_popularidad
    FROM estadisticas e
    INNER JOIN artistas a ON e.artista_id = a.artista_id) sub
GROUP BY nombre ORDER BY Cambio_total_de_popularidad DESC;

-- 22. Cantidad de artistas

SELECT 
    COUNT(*) AS total_artistas
FROM
    artistas;

-- 23. Cantidad de registros/estadísticas

SELECT 
    COUNT(*) AS total_registros
FROM
    estadisticas;

-- 24. Cantidad de artistas agrupados por rangos de popularidad (Pregunta 20.)

SELECT 
    CASE
        WHEN e.popularidad > 90 THEN 'Excelente'
        WHEN e.popularidad > 70 THEN 'Bueno'
        WHEN e.popularidad > 50 THEN 'Pasable'
        ELSE 'Malo'
    END AS Indice_Popularidad,
    COUNT(*) AS cantidad_de_artistas
FROM
    estadisticas e
        INNER JOIN
    artistas a ON a.artista_id = e.artista_id
GROUP BY Indice_Popularidad
ORDER BY Indice_Popularidad DESC;
