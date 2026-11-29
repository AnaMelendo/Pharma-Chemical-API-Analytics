SELECT 
    a.api_name,
    p.supplier,
    COUNT(c.api_batch) AS total_batches,
    ROUND(AVG(c.actual_yield_pct), 2) AS avg_yield_pct,
    ROUND(AVG(l.hplc_purity_pct), 3) AS avg_hplc_purity,
    SUM(CASE 
        WHEN l.hplc_purity_pct < a.min_hplc_purity OR l.impurity_ppm > a.max_impurity_ppm 
        THEN 1 ELSE 0 
    END) AS rejected_batches
FROM fact_campaigns c
JOIN dim_apis a ON c.api_id = a.api_id
JOIN dim_suppliers p ON c.intermediate_id = p.intermediate_id
JOIN fact_lims l ON c.api_batch = l.api_batch
GROUP BY a.api_name, p.supplier
ORDER BY rejected_batches DESC;