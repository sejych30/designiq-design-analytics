# DesignIQ | Design Analytics & Recommendation System

**Python · SQL · Tableau · Product Analytics · Rule-Based Decision Support · OCR**

An independent portfolio project exploring how a digital design platform could help creators and small businesses identify quality issues and decide what to improve. DesignIQ combines a synthetic analytics workflow, three Tableau dashboards, a prioritised recommendation engine, and a separate local image-analysis prototype.

![Validated DesignIQ summary](visuals/designiq_validated_summary.png)

**[View original interactive Tableau dashboard](https://public.tableau.com/views/designiq_tableau_dashboard_17835120086120/Dashboard1ExecutiveOverview?:language=en-US&:display_count=n)**

## Business problem

Creators may need practical feedback on readability, layout complexity, branding and platform fit before publishing designs. DesignIQ demonstrates a way to turn design attributes into understandable quality metrics and prioritised improvement suggestions.

The analytics dataset contains **3,000 synthetic design records**, generated using seeded Python code. This is a proof of concept, not observed customer behaviour or evidence of real-world engagement uplift.

## Verified results

| Metric | Value | Definition |
| --- | ---: | --- |
| Designs | 3,000 | Unique synthetic design IDs |
| Average performance score | 61.21/100 | Generated score; not measured engagement |
| Average design health | 68.30/100 | Weighted composite score defined by generator |
| Average accessibility score | 74.48/100 | Generated contrast/readability proxy, not an accessibility compliance audit |
| Designs with issues | 2,173 (72.43%) | At least one of seven rule flags |
| High-priority designs | 677 (22.57%) | Primary issue is low accessibility or low readability |
| High-risk designs | 716 (23.87%) | Four or more overlapping issue flags |

The independent SQL audit reproduced the original notebook's issue flags, primary issue, priority and risk labels for all **3,000 designs with zero mismatches**. A synthetic unit test verifies thresholds and rule precedence.

## Insights and product recommendations

| Evidence from synthetic scenario | Potential feature / action | Real-world success metric to test |
| --- | --- | --- |
| High-text-density designs average 48.45/100 on generated performance vs 69.84 for low density (21.39 points lower). This relationship is explicitly encoded in the data generator. | Offer a pre-publish text-density and layout check, with suggestions to simplify and improve hierarchy. | User acceptance of suggestions, task completion and independently measured engagement in an A/B test. |
| 677 designs receive high-priority feedback; 273 have low accessibility as their primary issue and 404 have low readability. | Put the most urgent readability and accessibility suggestions first in a review queue. | Time to action, recommendation resolution rate, independent accessibility checks. |
| 1,005 designs have the high-text-density flag, but 531 have it as their primary issue because other rules have higher precedence. | Show both the top priority and additional detected issues, so creators do not miss overlapping problems. | Recommendation coverage and user comprehension. |
| Instagram has the highest high-risk proportion (88/311, 28.30%), while TikTok has the highest high-risk count (95/362, 26.24%). | Provide platform-specific review templates and investigate high-volume segments as well as high-rate segments. | Template fit and issue-resolution rate by platform, using actual user data. |

These are hypotheses and proposed product features, not measured improvements. The generator intentionally links design attributes and performance, so its patterns cannot establish causal effects or independently validate the scoring model.

## How the solution works

```mermaid
flowchart LR
    A[Synthetic design dataset] --> B[Python data preparation and feature engineering]
    B --> C[Seven design issue flags]
    C --> D[Risk count and primary issue rules]
    D --> E[SQL KPIs and validation]
    E --> F[Tableau dashboards]
    D --> G[Prioritised recommendation]

    H[Optional local image upload] --> I[OCR and image heuristics]
    I --> J[Prototype feedback and HTML report]
```

### Recommendation engine

The analysis assigns seven overlapping flags, then selects one primary issue using an ordered rule list:

| Order | Rule | Priority |
| --- | --- | --- |
| 1 | Accessibility score below 60 | High |
| 2 | Readability score below 60 | High |
| 3 | High text density | Medium |
| 4 | Brand-colour match below 60 | Medium |
| 5 | Platform fit below 60 | Medium |
| 6 | Complexity score at least 80 | Medium |
| 7 | Performance score below 60 | Low |
| 8 | No major issue | Low |

Risk is a separate measure: 0–1 flags = low, 2–3 = medium, 4 or more = high. These are heuristic thresholds selected for the proof of concept, not calibrated production severity ratings.

## Original Tableau dashboards

The original Tableau workbook and screenshots are preserved. The following dashboards demonstrate the BI workflow; the revised summary above adds explicit synthetic-data context.

| Dashboard | What it demonstrates |
| --- | --- |
| [Executive overview](visuals/tableau_dashboard_1_executive_overview.png) | KPI reporting, platform comparisons and issue/priority summaries |
| [Quality & accessibility](visuals/tableau_dashboard_2_quality_accessibility.png) | Exploratory analysis of generated quality characteristics |
| [Recommendation center](visuals/tableau_dashboard_3_recommendation_center.png) | Prioritisation and recommendation exploration |

The workbook is in [tableau/designiq_tableau_dashboard.twb](tableau/designiq_tableau_dashboard.twb). If the local data source is disconnected, point it to the included `data/processed/designiq_final_dataset.csv` in Tableau. The historical Tableau Public link is provided from the original project; its live state has not been independently re-tested in this refresh.

## Optional design upload prototype

[Local Streamlit prototype](app/designiq_app.py) accepts PNG/JPG images, uses Tesseract OCR and OpenCV/NumPy visual heuristics, and combines signals such as contrast, clutter, text density and aspect ratio into human-readable suggestions. Users can edit detected text, download an HTML report and optionally save analysis results locally.

This app is a **separate exploratory prototype**; its heuristics are not a trained ML model, an accessibility certification, or a validated extension of the synthetic performance scores.

Run it locally only:

```bash
python -m pip install -r requirements-app.txt
streamlit run app/designiq_app.py
```

Install the Tesseract OCR executable separately (for example, via Homebrew on macOS). OCR quality depends on the image and installed language support. The code has been syntax-checked, but the full Streamlit/OCR flow has not been run in the validation environment. Use non-sensitive sample designs; optional saves include filenames and detected text in a local CSV excluded by Git. Do not deploy this prototype to a shared server without a privacy and security review.

## Reproduce the validated analysis

The original synthetic data and notebooks are included in the repository. From the root:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python src/validate_designiq.py
```

Use `python3` instead of `python` on macOS if needed. The script checks IDs, missing values, score ranges and source-field consistency, then reconstructs the recommendation logic in SQLite and writes aggregate CSVs plus the dashboard. No external database server is necessary for this audit.

To rebuild the seeded synthetic dataset, run notebooks 01–04 in order with the notebook working directory set to `notebooks/`. Notebook 05 covers the original exploratory charts. The original SQL files 01–05 are the MySQL workflow, which requires an independently running MySQL server and import of the processed data.

| File | Purpose |
| --- | --- |
| [notebooks/](notebooks/) | Original generation, data understanding, feature engineering, recommendations, EDA |
| [sql/06_validated_design_model.sql](sql/06_validated_design_model.sql) | Independent reconstruction of design rules |
| [sql/07_validated_business_queries.sql](sql/07_validated_business_queries.sql) | Validation, KPIs, issue, priority and segment summaries |
| [src/validate_designiq.py](src/validate_designiq.py) | Reproducible validation and summary visual |
| [tests/test_design_rules.py](tests/test_design_rules.py) | Rule precedence and score-boundary regression test |
| [outputs/](outputs/) | Aggregate QA and analytical evidence |
| [docs/validation_notes.md](docs/validation_notes.md) | Data limitations and validation details |
| [app/designiq_app.py](app/designiq_app.py) | Original local image-analysis prototype, added to the portfolio with minor safety safeguards |

## About this project

Original project by Sejal Chaudhari, 2026. The December 2026 QA, documentation and summary visual were refreshed with AI assistance. The synthetic generation, original notebooks, SQL and Tableau visualisations are retained as the foundation of the case study.
