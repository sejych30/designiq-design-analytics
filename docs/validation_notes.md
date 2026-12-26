# Validation and limitations

## Reconciliation

- Original raw and final datasets both contain 3,000 unique, non-null design IDs.
- All 33 original source fields match between the raw and final files after sorting by design ID.
- The original source scores are within 0–100 and no missing values were found.
- SQL reconstructs all seven issue flags, total issue count, risk, primary issue and priority using thresholds and precedence in the original feature and recommendation notebooks.
- All 3,000 records match the original labels; all five mismatch columns are zero.
- A regression test covers exact score thresholds (60 and 80), multiple simultaneous flags, recommendation precedence and healthy designs.
- The original Tableau executive screenshot's six headline KPIs (3,000; 61.21; 68.30; 74.48; 72.43%; 22.57%) reconcile with the original data and SQL.
- The original "AI-powered" phrasing has been clarified: the recommendation engine is deterministic, and the image-upload prototype combines OCR with image heuristics, not a trained predictive model.

## Data and metric distinctions

The original generator uses fixed random seeds and explicitly incorporates platform fit, accessibility, branding, readability and complexity into the performance score, followed by simulated engagement rates. It also penalizes high text density and embeds other assumptions. The analytics demonstrate a reporting and decision-support workflow, but correlations cannot validate this assumed relationship. The score is not a measured business outcome, and a lift in this generated score cannot be presented as an increase in real engagement.

A primary issue is first-match and exclusive; flags are overlapping. The count of 531 high-text-density primary issues is not equivalent to all 1,005 designs carrying that flag. High priority (677) and high risk (716) use different definitions and need not match.

## Product evaluation

To evaluate potential product value in practice, collect consented, representative design and usage data; review recommendation quality with human designers; measure false positives and accessibility independently; then test suggestion acceptance, time to publish and real engagement or conversion in controlled experiments. Avoid using this proof of concept to certify accessibility.

## Prototype scope and privacy

The supplied original Streamlit source was not present in the previous repository. It was added for local demonstration, with HTML escaping and CSV formula-string safeguards. The app uses OCR and visual heuristics, and its output score is separate from the synthetic dataset. No live OCR or Streamlit execution was performed in this environment because the dependencies are not installed; only syntax was checked. The prototype's optional CSV log stores filenames and extracted text, so the log is excluded from version control. Do not use private or client material or expose the prototype publicly without assessing permissions, data retention and security.

The original Tableau workbook and screenshots are preserved. Their numbers have been audited against the dataset, but the Tableau Public interactive session and workbook rendering were not tested here.
