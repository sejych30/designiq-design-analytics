USE designiq_analytics;

-- 1. Platform performance analysis
SELECT
    platform,
    COUNT(*) AS total_designs,
    ROUND(AVG(performance_score), 2) AS avg_performance_score,
    ROUND(AVG(design_health_score), 2) AS avg_design_health_score,
    ROUND(AVG(accessibility_score), 2) AS avg_accessibility_score,
    ROUND(AVG(platform_fit_score), 2) AS avg_platform_fit_score,
    ROUND(AVG(engagement_rate), 2) AS avg_engagement_rate
FROM designiq_final
GROUP BY platform
ORDER BY avg_performance_score DESC;


-- 2. Design style performance
SELECT
    design_style,
    COUNT(*) AS total_designs,
    ROUND(AVG(performance_score), 2) AS avg_performance_score,
    ROUND(AVG(design_health_score), 2) AS avg_design_health_score,
    ROUND(AVG(engagement_rate), 2) AS avg_engagement_rate
FROM designiq_final
GROUP BY design_style
ORDER BY avg_performance_score DESC;


-- 3. Colour palette performance
SELECT
    colour_palette,
    COUNT(*) AS total_designs,
    ROUND(AVG(performance_score), 2) AS avg_performance_score,
    ROUND(AVG(brand_colour_match_score), 2) AS avg_brand_match_score,
    ROUND(AVG(accessibility_score), 2) AS avg_accessibility_score
FROM designiq_final
GROUP BY colour_palette
ORDER BY avg_performance_score DESC;


-- 4. Text density impact
SELECT
    text_density,
    COUNT(*) AS total_designs,
    ROUND(AVG(performance_score), 2) AS avg_performance_score,
    ROUND(AVG(readability_score), 2) AS avg_readability_score,
    ROUND(AVG(accessibility_score), 2) AS avg_accessibility_score,
    ROUND(AVG(design_complexity_score), 2) AS avg_complexity_score
FROM designiq_final
GROUP BY text_density
ORDER BY avg_performance_score DESC;


-- 5. Logo usage and brand consistency
SELECT
    has_logo,
    COUNT(*) AS total_designs,
    ROUND(AVG(brand_colour_match_score), 2) AS avg_brand_consistency_score,
    ROUND(AVG(performance_score), 2) AS avg_performance_score,
    ROUND(AVG(design_health_score), 2) AS avg_design_health_score
FROM designiq_final
GROUP BY has_logo
ORDER BY avg_brand_consistency_score DESC;


-- 6. User type analysis
SELECT
    user_type,
    COUNT(*) AS total_designs,
    ROUND(AVG(performance_score), 2) AS avg_performance_score,
    ROUND(AVG(design_health_score), 2) AS avg_design_health_score,
    ROUND(AVG(brand_colour_match_score), 2) AS avg_brand_consistency_score,
    ROUND(AVG(accessibility_score), 2) AS avg_accessibility_score
FROM designiq_final
GROUP BY user_type
ORDER BY avg_design_health_score DESC;


-- 7. Template type performance
SELECT
    template_type,
    COUNT(*) AS total_designs,
    ROUND(AVG(performance_score), 2) AS avg_performance_score,
    ROUND(AVG(platform_fit_score), 2) AS avg_platform_fit_score,
    ROUND(AVG(engagement_rate), 2) AS avg_engagement_rate
FROM designiq_final
GROUP BY template_type
ORDER BY avg_performance_score DESC;


-- 8. High-risk designs by platform
SELECT
    platform,
    COUNT(*) AS high_risk_designs,
    ROUND(COUNT(*) * 100.0 / (
        SELECT COUNT(*) 
        FROM designiq_final d2 
        WHERE d2.platform = designiq_final.platform
    ), 2) AS high_risk_percentage
FROM designiq_final
WHERE design_risk_level = 'High Risk'
GROUP BY platform
ORDER BY high_risk_percentage DESC;