# DesignIQ: AI-Powered Design Analytics & Recommendation System

DesignIQ is an end-to-end design analytics and recommendation project inspired by platforms like Canva. The project explores how design characteristics such as text density, readability, accessibility, layout complexity, platform fit, and brand consistency can affect design performance.

The first version of DesignIQ focuses on analytics and recommendation logic using a synthetic design performance dataset. The next version will extend this into an AI-powered image upload tool where users can upload real design images and receive personalised design improvement recommendations.

## Project Objective

Many creators and small businesses design social media posts, flyers, posters, resumes, and presentations without knowing what actually makes a design perform well. DesignIQ aims to solve this by identifying design quality issues and recommending improvements.

The project answers questions such as:

- Which design issues appear most often?
- How does text density affect design performance?
- Which platforms have more high-risk designs?
- How are accessibility and performance related?
- What recommendations should be given based on detected design issues?

## Tools Used

- Python
- Pandas
- NumPy
- MySQL
- SQL
- Tableau Public
- VS Code
- Jupyter Notebook
- GitHub

## Project Workflow

1. Generated a synthetic dataset of 3,000 design records.
2. Performed exploratory data analysis.
3. Engineered design quality and performance features.
4. Created rule-based recommendation logic.
5. Built SQL queries for KPIs, business analysis, and recommendations.
6. Developed Tableau dashboards for executive insights and recommendation exploration.
7. Published the final Tableau dashboard to Tableau Public.

## Dataset Overview

The dataset contains 3,000 design records with features such as:

- Platform
- Template type
- Design category
- Design style
- Colour palette
- Font style
- Text density
- Image count
- Element count
- Readability score
- Accessibility score
- Design complexity score
- Platform fit score
- Performance score
- Design health score
- Issue detected
- Recommendation
- Priority level
- Design risk level

## Key Metrics

| Metric | Value |
|---|---:|
| Total Designs | 3,000 |
| Average Performance Score | 61.21 |
| Average Design Health Score | 68.30 |
| Average Accessibility Score | 74.48 |
| Designs with Issues | 72.43% |
| High Priority Designs | 22.57% |

## Key Insights

### 1. Most designs had improvement opportunities

72.43% of designs had at least one detected issue. This shows that design quality issues are common and can be systematically identified through analytics.

### 2. High text density reduced performance

Designs with high text density had a much lower average performance score compared to low and medium text-density designs.

| Text Density | Avg Performance Score |
|---|---:|
| Low | 69.84 |
| Medium | 65.51 |
| High | 48.45 |

### 3. Recommendation priorities help focus action

The recommendation system classified designs into Low, Medium, and High priority levels, helping users focus on the most urgent design improvements first.

### 4. Accessibility and readability matter

The analysis showed that accessibility and readability are important quality indicators. Designs with weaker readability or accessibility were more likely to receive improvement recommendations.

### 5. Some platforms had more high-risk designs

The dashboard highlights which platforms had more high-risk designs, helping creators understand where design optimisation may be most needed.

## Recommendation Logic

The recommendation system detects issues such as:

- High text density
- Low readability
- Low accessibility
- Weak brand consistency
- Poor platform fit
- High design complexity
- Low performance

Each design is assigned:

- Issue detected
- Recommendation category
- Priority level
- Design risk level
- Actionable recommendation

Example recommendation:

> If a design has high text density, the system recommends reducing text, improving spacing, and increasing visual hierarchy.

## Tableau Dashboard

The Tableau dashboard contains three main pages:

1. Executive Overview
2. Quality & Accessibility Analysis
3. Recommendation Center

[View the DesignIQ Tableau Dashboard](https://public.tableau.com/views/designiq_tableau_dashboard_17835120086120/Dashboard1ExecutiveOverview?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)

### Dashboard 1: Executive Overview

![Executive Overview](visuals/tableau_dashboard_1_executive_overview.png)

### Dashboard 2: Quality & Accessibility Analysis

![Quality & Accessibility](visuals/tableau_dashboard_2_quality_accessibility.png)

### Dashboard 3: Recommendation Center

![Recommendation Center](visuals/tableau_dashboard_3_recommendation_center.png)

## SQL Analysis

The SQL analysis includes:

- KPI queries
- Business performance queries
- Platform-based analysis
- Issue distribution analysis
- Recommendation priority analysis
- High-risk design analysis

SQL files are stored in the `sql/` folder.

## Project Structure

```text
designiq-design-analytics/
│
├── app/
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── notebooks/
├── sql/
├── tableau/
├── visuals/
├── README.md
├── project_summary.md
├── requirements.txt
└── .gitignore