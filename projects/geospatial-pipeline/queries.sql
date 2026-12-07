-- Executed with SQLite (not PostGIS).
SELECT district,population_2025,share_pct,distance_km FROM districts ORDER BY population_2025 DESC;
SELECT CASE WHEN distance_km<20 THEN '0–<20 km' WHEN distance_km<40 THEN '20–<40 km' ELSE '40+ km' END AS band, COUNT(*) AS districts, SUM(population_2025) AS population FROM districts GROUP BY 1 ORDER BY MIN(distance_km);
SELECT d.district,d.population_2025 FROM district_index r JOIN districts d ON d.rowid=r.id WHERE r.min_lon<=40 AND r.max_lon>=39.5 AND r.min_lat<=41.1 AND r.max_lat>=40.8 ORDER BY d.population_2025 DESC;
