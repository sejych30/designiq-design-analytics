USE designiq_analytics;

DROP TABLE IF EXISTS designiq_final;

CREATE TABLE designiq_final (
    design_id VARCHAR(20),
    created_date DATE,
    user_type VARCHAR(50),
    platform VARCHAR(50),
    template_type VARCHAR(50),
    design_category VARCHAR(50),
    design_style VARCHAR(50),
    colour_palette VARCHAR(50),
    font_style VARCHAR(50),
    text_density VARCHAR(20),

    image_count INT,
    element_count INT,
    has_logo BOOLEAN,

    brand_colour_match_score INT,
    contrast_score INT,
    readability_score INT,
    accessibility_score INT,
    design_complexity_score INT,
    platform_fit_score INT,

    impressions INT,
    reach INT,
    likes INT,
    comments INT,
    shares INT,
    saves INT,
    clicks INT,

    engagement_rate DECIMAL(10,2),
    click_rate DECIMAL(10,2),
    save_rate DECIMAL(10,2),
    share_rate DECIMAL(10,2),
    download_count INT,

    performance_score INT,
    design_health_score INT,

    performance_level VARCHAR(20),
    design_health_level VARCHAR(20),
    brand_consistency_level VARCHAR(20),
    accessibility_level VARCHAR(20),
    platform_fit_level VARCHAR(20),
    readability_level VARCHAR(20),

    is_high_performing BOOLEAN,
    is_low_performing BOOLEAN,
    is_off_brand BOOLEAN,
    is_low_accessibility BOOLEAN,
    is_low_readability BOOLEAN,
    is_poor_platform_fit BOOLEAN,
    is_high_complexity BOOLEAN,
    is_high_text_density BOOLEAN,

    issue_count INT,
    design_risk_level VARCHAR(30),

    issue_detected VARCHAR(100),
    recommendation TEXT,
    recommendation_category VARCHAR(100),
    priority_level VARCHAR(20)
);