# COVID-19 risk perception across ten countries

MSDA7005 · Group 6

How did perceived infection risk vary across ten country samples? How was it associated with self-rated health and conspiracy beliefs after adjusting for age, gender and country?

## Reproduce the analysis

1. Download and extract this repository. Use Python 3.14 in a fresh environment. We tested Python 3.14.6.
2. Download the full cleaned CSV from the [ICSMP data repository](https://osf.io/tfsza/) under **Data → Cleaned data**. Choose `ICSMP_cleaned_data_v2.csv` and place it beside `analysis.py`. The [CSV listed in the original paper](https://osf.io/ypkrc/) may have the older name `ICSMP_cleaned_data.csv`, which the script also accepts. Avoid the filtered “nobots” file. Use v2 to match the report.
3. Open a terminal in the extracted folder and run these commands.

```bash
python -m pip install -r requirements.txt
python analysis.py
```

## Check the results

The script selects 11,327 of 51,404 responses. It keeps valid zeros and requires a risk rating, a health rating and all four belief items. The descriptive sample has 11,066 respondents. Requiring age and gender leaves 10,998 for OLS.

Look in `outputs/` for country summaries and regression results, and in `outputs/figures/` for plots. In `multiple_regression_results.csv`, the coefficients should round to −0.664 for health and +1.222 for mean belief score. These are adjusted associations in risk percentage points. The model uses HC3 standard errors and treats Australia and male respondents as reference categories.

Keep the source CSV and generated respondent-level files local. Rerunning the script replaces generated outputs.

## Data source

Azevedo et al. (2023). [Social and moral psychology of COVID-19 across 69 countries](https://doi.org/10.1038/s41597-023-02080-8). Scientific Data, 10, 272.
