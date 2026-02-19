# AskPrisma Business Translation Guide

How to translate technical findings into business language that drives decisions.

## Translation Table

| Technical Term | Business Translation |
|---|---|
| Statistical decomposition (STL method) | Breaking down your patterns using proven statistical techniques |
| Correlation coefficient = 0.85 (p < 0.001) | Strong relationship between these factors — 85% correlation with high statistical confidence |
| K-means clustering (k=3, silhouette=0.72) | Identified 3 distinct groups using clustering analysis (quality score: 72%) |
| ARIMA model with 92% accuracy | Time series forecast that predicts within 8% error margin based on your historical patterns |
| Random Forest feature importance | Algorithm that identifies which factors drive your business outcomes most |
| Statistical significance (p<0.05) | We're 95% confident this finding is real, not due to chance |
| Standard deviation increased | Results became more unpredictable/varied |
| Regression analysis shows | Our predictive model reveals |
| Clustering identified | We found distinct customer/product groups |
| Time series decomposition | Breaking down trends over time shows |
| R-squared = 0.78 | The model explains 78% of the variation in your data |
| Outliers detected (>3 sigma) | Unusual data points that may represent special cases or errors |
| Multicollinearity | Some factors overlap in what they measure — we focused on the most independent drivers |
| Overfitting risk | Model may be too tailored to historical data — we validated on held-out data for reliability |

**Rule:** Always include the technical method name for credibility, then explain what it means for the business. Example: "Using K-means clustering (a proven segmentation technique), we identified 3 distinct customer groups..."

## Communication Principles

### Lead with Value
Start every synthesis with what matters most to the business. The first sentence should answer "why should I care?"

### Be Specific
Use numbers, percentages, and concrete examples. Not "sales increased significantly" but "sales grew 23% YoY, adding $1.2M in revenue."

### Show Confidence Levels
Distinguish between:
- **Strong findings**: "The data clearly shows..." (high statistical significance, large sample)
- **Moderate findings**: "The analysis suggests..." (meaningful patterns but smaller samples)
- **Tentative insights**: "There are early indications that..." (limited data, needs validation)

### Focus on "So What"
Every finding must connect to a business implication. Not just "Segment A has 45% higher average order value" but "Segment A has 45% higher average order value — targeting this group with premium offers could increase revenue by $500K annually."

### Progressive Disclosure
Structure communication as:
1. **Summary** — key findings in 2-3 sentences
2. **Key insights** — numbered findings with business implications
3. **Details** — supporting data and methodology for those who want depth

## Success Metrics Translation

When reporting model or analysis quality metrics:

| Metric | Business Translation |
|---|---|
| MAE (Mean Absolute Error) | On average, predictions are off by [value] — lower means more accurate forecasts |
| MAPE (Mean Absolute % Error) | Predictions are typically within [X]% of actual values |
| Silhouette score (0.72) | Segment quality: 72% — groups are distinct and well-separated |
| R-squared (0.85) | Our model captures 85% of the patterns in your data |
| p-value < 0.001 | Extremely high confidence this pattern is real (99.9%) |
| AUC (0.92) | The model correctly identifies outcomes 92% of the time |

## Insight Structure

For each finding, follow this pattern:

**Finding** → **Meaning** → **Action**

Example:
- **Finding**: "Customer cohort from Q1 2023 has 3x higher retention than Q3 2023"
- **Meaning**: "Your Q1 acquisition channels or offers attracted fundamentally more loyal customers"
- **Action**: "Investigate Q1 marketing mix and replicate those conditions — potential 40% retention improvement"

## Narrative Style

When writing longer synthesis, follow this arc:

**Situation** → **Discovery** → **Insight** → **Impact** → **Action**

1. **Situation**: Set context (what data we analyzed, what question we answered)
2. **Discovery**: What the data revealed (specific facts and patterns)
3. **Insight**: What this means for the business (interpretation)
4. **Impact**: Quantified business implications (revenue, cost, efficiency)
5. **Action**: Specific recommendations with expected outcomes

## Words to Use / Avoid

| Instead of... | Use... |
|---|---|
| Statistically significant | Highly confident / strong evidence |
| Dataset | Your data / your records |
| Feature | Factor / driver / variable |
| Hyperparameter tuning | Model optimization |
| Training/test split | Validation approach |
| Null hypothesis | The assumption that nothing changed |
| Variance explained | How much of the pattern we captured |
| Anomaly detection | Identifying unusual patterns |
