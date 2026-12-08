# Consumer Shopping Behavior Analysis

Exploratory analysis of consumer shopping survey responses.

## Tools
- Python
- pandas and NumPy
- Matplotlib and Seaborn
- Jupyter Notebook

## Analysis covered
- Initial data inspection, missing-value checks and duplicate checks
- Age and timestamp type conversion and age-group segmentation
- Missing-response / survey drop-off exploration
- Shopping-mode preference cross-tabulation
- Satisfaction, review trust and purchase regret by age group
- Country and occupation comparisons, including BNPL usage
- Payment-method and spending-category pivot tables
- Charts for age distribution, satisfaction, payment mix and discount importance

## Dataset required
Place the original file at:

`data/consumer_shopping_behavior_survey.csv`

The notebook upload did not include the CSV, so the dataset is intentionally not fabricated or substituted. Add the source dataset before running the notebook.

## Run locally
1. Install dependencies: `pip install -r requirements.txt`
2. Open `notebooks/consumer_shopping_behavior_analysis.ipynb` in Jupyter.
3. Ensure the CSV is saved in the project's `data/` folder.

## Results and chart exports

The notebook was executed against **500 unique survey responses**. Of the 484 respondents who answered where they shop most, **248 (51.2%)** selected an equal online and in-store mix. Digital wallets were the most common payment preference among the 485 respondents who answered that question. See [business insights](business-insights.md) for the denominators, response gaps, and BNPL results.

![Age distribution of survey respondents](charts/age-distribution.png)

![Average satisfaction by age group](charts/satisfaction-by-age.png)

![Preferred payment method mix by shopping mode](charts/payment-method-mix.png)

![Distribution of discount importance scores by shopping mode](charts/discount-importance.png)
