USE designiq_analytics;

-- 1. High-priority recommendations
SELECT
    issue_detected,
    recommendation_category,
    COUNT(*) AS total_high_priority_cases,
    ROUND(AVG(performance_score), 2) AS avg_performance_score,
    ROUND(AVG(design_health_score), 2) AS avg_design_health_score
FROM designiq_final
WHERE priority_level = 'High'
GROUP BY issue_detected, recommendation_category
ORDER BY total_high_priority_cases DESC;


-- 2. Recommendations by platform
SELECT
    platform,
    recommendation_category,
    COUNT(*) AS total_recommendations,
    ROUND(AVG(design_health_score), 2) AS avg_design_health_score
FROM designiq_final
GROUP BY platform, recommendation_category
ORDER BY platform, total_recommendations DESC;


-- 3. Most common recommendations
SELECT
    recommendation,
    recommendation_category,
    priority_level,
    COUNT(*) AS recommendation_count
FROM designiq_final
GROUP BY recommendation, recommendation_category, priority_level
ORDER BY recommendation_count DESC;


-- 4. Designs needing urgent improvement
SELECT
    design_id,
    platform,
    template_type,
    design_style,
    text_density,
    performance_score,
    design_health_score,
    accessibility_score,
    readability_score,
    brand_colour_match_score,
    issue_detected,
    recommendation,
    priority_level
FROM designiq_final
WHERE priority_level = 'High'
ORDER BY design_health_score ASC
LIMIT 20;


-- 5. Low health designs by issue
SELECT
    issue_detected,
    COUNT(*) AS low_health_designs,
    ROUND(AVG(design_health_score), 2) AS avg_design_health_score,
    ROUND(AVG(performance_score), 2) AS avg_performance_score
FROM designiq_final
WHERE design_health_score < 60
GROUP BY issue_detected
ORDER BY low_health_designs DESC;


-- 6. Recommendation categories by risk level
SELECT
    design_risk_level,
    recommendation_category,
    COUNT(*) AS total_designs
FROM designiq_final
GROUP BY design_risk_level, recommendation_category
ORDER BY design_risk_level, total_designs DESC;


-- 7. Improvement opportunity summary
SELECT
    COUNT(*) AS total_designs,
    SUM(CASE WHEN issue_detected != 'No major issue' THEN 1 ELSE 0 END) AS designs_with_issues,
    ROUND(SUM(CASE WHEN issue_detected != 'No major issue' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS issue_percentage,
    SUM(CASE WHEN priority_level = 'High' THEN 1 ELSE 0 END) AS high_priority_designs,
    ROUND(SUM(CASE WHEN priority_level = 'High' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS high_priority_percentage
FROM designiq_final;