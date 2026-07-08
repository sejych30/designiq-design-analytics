USE designiq_analytics;

-- 1. Overall DesignIQ KPIs
SELECT
    COUNT(*) AS total_designs,
    ROUND(AVG(performance_score), 2) AS avg_performance_score,
    ROUND(AVG(design_health_score), 2) AS avg_design_health_score,
    ROUND(AVG(brand_colour_match_score), 2) AS avg_brand_consistency_score,
    ROUND(AVG(accessibility_score), 2) AS avg_accessibility_score,
    ROUND(AVG(platform_fit_score), 2) AS avg_platform_fit_score,
    ROUND(AVG(engagement_rate), 2) AS avg_engagement_rate
FROM designiq_final;


-- 2. Designs by Platform
SELECT
    platform,
    COUNT(*) AS total_designs,
    ROUND(AVG(performance_score), 2) AS avg_performance_score,
    ROUND(AVG(design_health_score), 2) AS avg_design_health_score,
    ROUND(AVG(engagement_rate), 2) AS avg_engagement_rate
FROM designiq_final
GROUP BY platform
ORDER BY avg_performance_score DESC;


-- 3. Designs by Template Type
SELECT
    template_type,
    COUNT(*) AS total_designs,
    ROUND(AVG(performance_score), 2) AS avg_performance_score,
    ROUND(AVG(design_health_score), 2) AS avg_design_health_score,
    ROUND(AVG(engagement_rate), 2) AS avg_engagement_rate
FROM designiq_final
GROUP BY template_type
ORDER BY avg_performance_score DESC;


-- 4. Performance by Design Style
SELECT
    design_style,
    COUNT(*) AS total_designs,
    ROUND(AVG(performance_score), 2) AS avg_performance_score,
    ROUND(AVG(design_health_score), 2) AS avg_design_health_score,
    ROUND(AVG(engagement_rate), 2) AS avg_engagement_rate
FROM designiq_final
GROUP BY design_style
ORDER BY avg_performance_score DESC;


-- 5. Issue Distribution
SELECT
    issue_detected,
    COUNT(*) AS issue_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM designiq_final), 2) AS percentage_of_designs
FROM designiq_final
GROUP BY issue_detected
ORDER BY issue_count DESC;


-- 6. Recommendation Priority Distribution
SELECT
    priority_level,
    COUNT(*) AS total_recommendations,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM designiq_final), 2) AS percentage_of_designs
FROM designiq_final
GROUP BY priority_level
ORDER BY total_recommendations DESC;


-- 7. Design Risk Level Distribution
SELECT
    design_risk_level,
    COUNT(*) AS total_designs,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM designiq_final), 2) AS percentage_of_designs
FROM designiq_final
GROUP BY design_risk_level
ORDER BY total_designs DESC;