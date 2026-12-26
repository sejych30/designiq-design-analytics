-- Rebuild the original feature and recommendation rules independently.
-- Source grain: one synthetic row per design_id. No joins inflate the counts.
DROP VIEW IF EXISTS validated_designs;
CREATE VIEW validated_designs AS
WITH flags AS (
    SELECT *,
           CASE WHEN performance_score < 60 THEN 1 ELSE 0 END AS is_low_performing,
           CASE WHEN brand_colour_match_score < 60 THEN 1 ELSE 0 END AS is_off_brand,
           CASE WHEN accessibility_score < 60 THEN 1 ELSE 0 END AS is_low_accessibility,
           CASE WHEN readability_score < 60 THEN 1 ELSE 0 END AS is_low_readability,
           CASE WHEN platform_fit_score < 60 THEN 1 ELSE 0 END AS is_poor_platform_fit,
           CASE WHEN design_complexity_score >= 80 THEN 1 ELSE 0 END AS is_high_complexity,
           CASE WHEN text_density = 'High' THEN 1 ELSE 0 END AS is_high_text_density
    FROM designs_raw
), counted AS (
    SELECT *, is_low_performing + is_off_brand + is_low_accessibility +
              is_low_readability + is_poor_platform_fit + is_high_complexity +
              is_high_text_density AS issue_count
    FROM flags
)
SELECT *,
       CASE WHEN issue_count >= 4 THEN 'High Risk'
            WHEN issue_count >= 2 THEN 'Medium Risk'
            ELSE 'Low Risk' END AS design_risk_level,
       -- First-match precedence: one primary issue, even if multiple flags are true.
       CASE WHEN is_low_accessibility = 1 THEN 'Low accessibility'
            WHEN is_low_readability = 1 THEN 'Low readability'
            WHEN is_high_text_density = 1 THEN 'High text density'
            WHEN is_off_brand = 1 THEN 'Weak brand consistency'
            WHEN is_poor_platform_fit = 1 THEN 'Poor platform fit'
            WHEN is_high_complexity = 1 THEN 'High design complexity'
            WHEN is_low_performing = 1 THEN 'Low performance'
            ELSE 'No major issue' END AS issue_detected,
       CASE WHEN is_low_accessibility = 1 OR is_low_readability = 1 THEN 'High'
            WHEN is_high_text_density = 1 OR is_off_brand = 1
                 OR is_poor_platform_fit = 1 OR is_high_complexity = 1 THEN 'Medium'
            ELSE 'Low' END AS priority_level
FROM counted;
