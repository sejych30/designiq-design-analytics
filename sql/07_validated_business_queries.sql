-- name: kpis
SELECT COUNT(*) AS designs, COUNT(DISTINCT design_id) AS unique_designs,
       ROUND(AVG(performance_score),2) AS avg_performance_score,
       ROUND(AVG(design_health_score),2) AS avg_design_health_score,
       ROUND(AVG(accessibility_score),2) AS avg_accessibility_score,
       SUM(CASE WHEN issue_count > 0 THEN 1 ELSE 0 END) AS flagged_designs,
       ROUND(100.0*AVG(CASE WHEN issue_count > 0 THEN 1 ELSE 0 END),2) AS flagged_pct,
       SUM(CASE WHEN priority_level = 'High' THEN 1 ELSE 0 END) AS high_priority_designs,
       ROUND(100.0*AVG(CASE WHEN priority_level = 'High' THEN 1 ELSE 0 END),2) AS high_priority_pct,
       SUM(CASE WHEN design_risk_level = 'High Risk' THEN 1 ELSE 0 END) AS high_risk_designs
FROM validated_designs;

-- name: text_density
SELECT text_density, COUNT(*) AS designs,
       ROUND(AVG(performance_score),2) AS avg_performance_score,
       ROUND(AVG(readability_score),2) AS avg_readability_score,
       ROUND(AVG(accessibility_score),2) AS avg_accessibility_score
FROM validated_designs
GROUP BY text_density
ORDER BY CASE text_density WHEN 'Low' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END;

-- name: primary_issues
SELECT issue_detected AS primary_issue, COUNT(*) AS designs,
       ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM validated_designs),2) AS pct_all_designs
FROM validated_designs GROUP BY issue_detected ORDER BY designs DESC;

-- name: overlapping_flags
-- Counts overlap: one design can trigger multiple flags.
SELECT 'Low performance' AS issue_flag, SUM(is_low_performing) AS designs FROM validated_designs
UNION ALL SELECT 'Weak brand consistency', SUM(is_off_brand) FROM validated_designs
UNION ALL SELECT 'Low accessibility', SUM(is_low_accessibility) FROM validated_designs
UNION ALL SELECT 'Low readability', SUM(is_low_readability) FROM validated_designs
UNION ALL SELECT 'Poor platform fit', SUM(is_poor_platform_fit) FROM validated_designs
UNION ALL SELECT 'High design complexity', SUM(is_high_complexity) FROM validated_designs
UNION ALL SELECT 'High text density', SUM(is_high_text_density) FROM validated_designs
ORDER BY designs DESC;

-- name: priority
SELECT priority_level, COUNT(*) AS designs,
       ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM validated_designs),2) AS pct_all_designs
FROM validated_designs GROUP BY priority_level
ORDER BY CASE priority_level WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END;

-- name: platform_risk
SELECT platform, COUNT(*) AS designs,
       SUM(CASE WHEN design_risk_level='High Risk' THEN 1 ELSE 0 END) AS high_risk_designs,
       ROUND(100.0*AVG(CASE WHEN design_risk_level='High Risk' THEN 1 ELSE 0 END),2) AS high_risk_pct,
       ROUND(AVG(performance_score),2) AS avg_performance_score
FROM validated_designs GROUP BY platform ORDER BY high_risk_pct DESC;

-- name: validation
SELECT COUNT(*) AS compared_designs,
       SUM(CASE WHEN v.issue_count <> f.issue_count THEN 1 ELSE 0 END) AS issue_count_mismatch,
       SUM(CASE WHEN v.issue_detected <> f.issue_detected THEN 1 ELSE 0 END) AS primary_issue_mismatch,
       SUM(CASE WHEN v.priority_level <> f.priority_level THEN 1 ELSE 0 END) AS priority_mismatch,
       SUM(CASE WHEN v.design_risk_level <> f.design_risk_level THEN 1 ELSE 0 END) AS risk_mismatch,
       SUM(CASE WHEN v.is_low_performing <> f.is_low_performing
                 OR v.is_off_brand <> f.is_off_brand
                 OR v.is_low_accessibility <> f.is_low_accessibility
                 OR v.is_low_readability <> f.is_low_readability
                 OR v.is_poor_platform_fit <> f.is_poor_platform_fit
                 OR v.is_high_complexity <> f.is_high_complexity
                 OR v.is_high_text_density <> f.is_high_text_density THEN 1 ELSE 0 END) AS flag_mismatch
FROM validated_designs v JOIN designs_final f ON v.design_id = f.design_id;
