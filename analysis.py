"""Reproduce Group 6's ten-country survey analysis and plots."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf

root = Path(__file__).resolve().parent
raw_file = root / 'ICSMP_cleaned_data_v2.csv'
if not raw_file.exists():
    raw_file = root / 'ICSMP_cleaned_data.csv'
if not raw_file.exists():
    raise FileNotFoundError("Place the cleaned ICSMP CSV beside analysis.py (see README.md).")
analysis_dir = root / 'outputs'
output_dir = analysis_dir / 'figures'
output_dir.mkdir(parents=True, exist_ok=True)

# Select by ISO3 to include both Canadian language groups.
columns = ['participantID', 'ISO3', 'riskperc1', 'health_cond',
           'ctheory1', 'ctheory2', 'ctheory3', 'ctheory4', 'age', 'sex1']
raw = pd.read_csv(raw_file, encoding='latin1', usecols=columns)
countries = {
    'AUS': 'Australia', 'CAN': 'Canada', 'CHN': 'China',
    'FRA': 'France', 'DEU': 'Germany', 'JPN': 'Japan',
    'NGA': 'Nigeria', 'SGP': 'Singapore',
    'GBR': 'United Kingdom', 'USA': 'United States'
}
data = raw[raw['ISO3'].isin(countries)].copy()
print('Full dataset:', len(raw))
print('Selected ten-country sample:', len(data))
print('Repeated participant IDs:', data['participantID'].duplicated().sum())

core_columns = ['riskperc1', 'health_cond', 'ctheory1', 'ctheory2', 'ctheory3', 'ctheory4']
print('Missing values before cleaning:')
print(data[core_columns + ['age', 'sex1']].isna().sum())

print('Core values outside expected ranges:')
for column in core_columns:
    data[column] = pd.to_numeric(data[column], errors='coerce')
    upper = 100 if column == 'riskperc1' else 10
    invalid = data[column].notna() & ~data[column].between(0, upper)
    print(column, int(invalid.sum()))
    data.loc[invalid, column] = float('nan')

clean = data.dropna(subset=core_columns).copy()
clean['conspiracy_score'] = clean[['ctheory1', 'ctheory2', 'ctheory3', 'ctheory4']].mean(axis=1)
clean['country_name'] = clean['ISO3'].map(countries)
print('Selected sample:', len(data))
print('Complete core responses:', len(clean))
print('Removed:', len(data) - len(clean))
print('Removed percentage:', round((len(data) - len(clean)) / len(data) * 100, 2))
print('Age range:', clean['age'].min(), clean['age'].max())
print('Gender codes observed:', clean['sex1'].dropna().unique())

# Export the cleaned analysis data (UTF-8 with BOM for Excel).
cleaned_file = analysis_dir / 'ten_country_cleaned.csv'
clean.to_csv(cleaned_file, index=False, encoding='utf-8-sig')
print('Saved:', cleaned_file)
print('Rows:', len(clean), 'Columns:', len(clean.columns))


print(clean[['riskperc1', 'health_cond', 'conspiracy_score', 'age']].describe().round(2).to_string())

country_table = pd.DataFrame()
country_table['selected_n'] = data.groupby('ISO3').size()
country_table['analysis_n'] = clean.groupby('ISO3').size()
country_table['removed_n'] = country_table['selected_n'] - country_table['analysis_n']
country_table['risk_mean'] = clean.groupby('ISO3')['riskperc1'].mean()
country_table['risk_sd'] = clean.groupby('ISO3')['riskperc1'].std()
country_table['health_mean'] = clean.groupby('ISO3')['health_cond'].mean()
country_table['conspiracy_mean'] = clean.groupby('ISO3')['conspiracy_score'].mean()
country_table['age_n'] = clean.groupby('ISO3')['age'].count()
country_table['age_mean'] = clean.groupby('ISO3')['age'].mean()
country_table['gender_n'] = clean.groupby('ISO3')['sex1'].count()
country_table.index = country_table.index.map(countries)
print(country_table.round(2).to_string())
print('Gender counts in analysis sample (including missing):')
print(clean['sex1'].value_counts(dropna=False).rename(index={1: 'Male', 2: 'Female', 3: 'Other'}).to_string())
country_table.to_csv(analysis_dir / 'ten_country_risk_summary.csv', index_label='country')

plot_data = country_table.sort_values('risk_mean')
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(plot_data.index, plot_data['risk_mean'], color='#437A9C')
for position, (country, row) in enumerate(plot_data.iterrows()):
    ax.text(row['risk_mean'] + 1, position,
            f"{row['risk_mean']:.1f}  (n={int(row['analysis_n']):,})", va='center', fontsize=9)
ax.set_xlim(0, 100)
ax.set_xlabel('Mean perceived personal infection risk (0-100)')
ax.set_title('Perceived infection risk in ten country samples')
ax.spines[['top', 'right']].set_visible(False)
fig.tight_layout()
fig.savefig(output_dir / '01_country_risk.png', dpi=160)
plt.close(fig)

country_order = clean.groupby('country_name')['riskperc1'].mean().sort_values(ascending=False).index.tolist()
fig, ax = plt.subplots(figsize=(12, 6))
ax.boxplot([clean.loc[clean['country_name'] == country, 'riskperc1'].values for country in country_order],
           tick_labels=country_order, patch_artist=True,
           boxprops={'facecolor': '#B8D2E2'},
           medianprops={'color': '#9B432A', 'linewidth': 2},
           flierprops={'marker': '.', 'markersize': 3, 'alpha': 0.35})
ax.set_ylabel('Perceived personal infection risk (0-100)')
ax.set_title('Distribution of perceived infection risk by country')
ax.set_ylim(-4, 104)
ax.tick_params(axis='x', rotation=35)
for label in ax.get_xticklabels():
    label.set_ha('right')
ax.spines[['top', 'right']].set_visible(False)
fig.tight_layout()
fig.savefig(output_dir / '04_country_risk_boxplot.png', dpi=160)
plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 5))
ax.scatter(clean['health_cond'], clean['riskperc1'], alpha=0.035, s=12, color='#437A9C', edgecolors='none')
ax.set(xlim=(-0.3, 10.3), ylim=(-3, 103), xlabel='Self-rated physical health (0-10)',
       ylabel='Perceived personal infection risk (0-100)', title='Physical health and perceived infection risk')
fig.tight_layout()
fig.savefig(output_dir / '02_health_risk.png', dpi=160)
plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 5))
ax.scatter(clean['conspiracy_score'], clean['riskperc1'], alpha=0.035, s=12, color='#A36A43', edgecolors='none')
ax.set(xlim=(-0.3, 10.3), ylim=(-3, 103), xlabel='Mean conspiracy belief score (0-10)',
       ylabel='Perceived personal infection risk (0-100)', title='Conspiracy beliefs and perceived infection risk')
fig.tight_layout()
fig.savefig(output_dir / '03_conspiracy_risk.png', dpi=160)
plt.close(fig)

print('Pooled Pearson correlations:')
print(clean[['riskperc1', 'health_cond', 'conspiracy_score']].corr().round(3).to_string())
print('Within-country Pearson correlations:')
for iso3, name in countries.items():
    subset = clean[clean['ISO3'] == iso3]
    health_r = subset['health_cond'].corr(subset['riskperc1'])
    conspiracy_r = subset['conspiracy_score'].corr(subset['riskperc1'])
    print(f'{name}: n={len(subset)}, health r={health_r:.3f}, conspiracy r={conspiracy_r:.3f}')

# Require complete demographic controls only for the regression.
model_columns = ['riskperc1', 'health_cond', 'conspiracy_score', 'age', 'sex1', 'ISO3']
regression_data = clean.dropna(subset=model_columns).copy()
print('Cleaned sample:', len(clean))
print('Regression sample:', len(regression_data))
print('Additional exclusions for missing age or gender:', len(clean) - len(regression_data))
print('Age range:', regression_data['age'].min(), regression_data['age'].max())
print('Gender counts:', regression_data['sex1'].value_counts().to_dict())
print('Regression sample by country:')
print(regression_data.groupby('country_name').size().to_string())

formula = ('riskperc1 ~ health_cond + conspiracy_score + age'
           ' + C(sex1, Treatment(reference=1))'
           ' + C(ISO3, Treatment(reference="AUS"))')
model = smf.ols(formula, data=regression_data).fit(cov_type='HC3')
print(model.summary())

intervals = model.conf_int()
regression_results = pd.DataFrame({
    'coefficient': model.params,
    'robust_se_HC3': model.bse,
    'ci_lower_95': intervals[0],
    'ci_upper_95': intervals[1],
    'p_value': model.pvalues
})
regression_results.to_csv(analysis_dir / 'multiple_regression_results.csv', encoding='utf-8-sig', index_label='term')
regression_data.to_csv(analysis_dir / 'ten_country_regression_sample.csv', index=False, encoding='utf-8-sig')
(analysis_dir / 'multiple_regression_summary.txt').write_text(model.summary().as_text(), encoding='utf-8')
print('Key coefficients (risk points per one-unit increase):')
print(regression_results.loc[['health_cond', 'conspiracy_score', 'age']].round(4).to_string())
print('R-squared:', round(model.rsquared, 4))
print('Adjusted R-squared:', round(model.rsquared_adj, 4))

predicted = model.fittedvalues
residuals = model.resid
outside = (predicted < 0) | (predicted > 100)
print('Prediction range:', round(predicted.min(), 2), round(predicted.max(), 2))
print('Predictions outside 0-100:', int(outside.sum()))
print('Design columns:', model.model.exog.shape[1])
print('Design rank:', np.linalg.matrix_rank(model.model.exog))
print('Residual mean:', round(residuals.mean(), 8))

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
axes[0].scatter(predicted, residuals, s=8, alpha=0.12, edgecolors='none')
axes[0].axhline(0, color='darkred', linewidth=1)
axes[0].set(xlabel='Fitted risk score', ylabel='Residual', title='Residuals versus fitted values')
sm.qqplot(residuals, line='s', ax=axes[1], markersize=2, alpha=0.25)
axes[1].set_title('Residual Q-Q plot')
fig.tight_layout()
fig.savefig(analysis_dir / 'figures/05_regression_diagnostics.png', dpi=160)
plt.close(fig)

# Additional plots used in the presentation
results = regression_results
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 15,
                     'text.color': '#243746', 'axes.labelcolor': '#243746',
                     'xtick.color': '#5A6D78', 'ytick.color': '#243746',
                     'svg.fonttype': 'none'})

# Fixed, descriptive score bands. No model is fitted to these grouped means.
bins = [0, 2, 4, 6, 8, 10]
labels = ['0–2', '>2–4', '>4–6', '>6–8', '>8–10']
fig, axes = plt.subplots(1, 2, figsize=(13, 4.2), sharey=True)
summaries = []
for ax, column, title, color in zip(
        axes, ['health_cond', 'conspiracy_score'],
        ['Self-rated physical health', 'Conspiracy beliefs'],
        ['#087F8C', '#173B57']):
    band = pd.cut(clean[column], bins=bins, labels=labels, include_lowest=True)
    summary = clean.groupby(band, observed=True)['riskperc1'].agg(['mean', 'count'])
    bars = ax.bar(labels, summary['mean'], color=color, width=0.62)
    for bar, mean, n in zip(bars, summary['mean'], summary['count']):
        ax.text(bar.get_x() + bar.get_width()/2, mean + 1.8,
                f'{mean:.1f}', ha='center', fontsize=14)
        ax.text(bar.get_x() + bar.get_width()/2, 3,
                f'n={n:,}', ha='center', fontsize=10, color='white')
    ax.set_title(title, loc='left', fontsize=18, fontweight='bold', pad=14)
    ax.set_xlabel('Score band (0–10)', labelpad=10)
    ax.set_ylim(0, 100)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.spines[['top', 'right']].set_visible(False)
    ax.spines[['left', 'bottom']].set_color('#D3DEE3')
    ax.tick_params(length=0, pad=8)
    summary = summary.reset_index().rename(columns={column: 'score_band'})
    summary['measure'] = column
    summaries.append(summary)
axes[0].set_ylabel('Mean perceived risk (0–100)', labelpad=12)
fig.tight_layout(w_pad=3)
for suffix in ['png', 'svg']:
    fig.savefig(output_dir / f'health_beliefs_grouped_means.{suffix}', dpi=200,
                bbox_inches='tight', pad_inches=0.12)
plt.close(fig)
pd.concat(summaries, ignore_index=True).to_csv(
    analysis_dir / 'health_beliefs_grouped_summary.csv', index=False, encoding='utf-8-sig')

# Same regression and HC3 confidence intervals as the report, without refitting.
terms = ['health_cond', 'conspiracy_score']
fig, ax = plt.subplots(figsize=(12, 3.6))
for y, term, color in zip([1, 0], terms, ['#087F8C', '#173B57']):
    row = results.loc[term]
    ax.errorbar(row['coefficient'], y,
                xerr=[[row['coefficient']-row['ci_lower_95']],
                      [row['ci_upper_95']-row['coefficient']]],
                fmt='o', color=color, markersize=10, capsize=7, linewidth=3)
    ax.text(row['coefficient'], y+0.23,
            f"B = {row['coefficient']:.3f}  [{row['ci_lower_95']:.3f}, {row['ci_upper_95']:.3f}]",
            ha='center', fontsize=15, color=color)
ax.axvline(0, color='#8C9BA4', linestyle='--', linewidth=1.2)
ax.set_yticks([1, 0], ['Self-rated health', 'Conspiracy beliefs'])
ax.set_xlim(-1.5, 2)
ax.set_ylim(-0.5, 1.6)
ax.set_xticks([-1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2])
ax.set_xlabel('Adjusted difference in risk score per 1-point increase', labelpad=12)
ax.spines[['top', 'right', 'left']].set_visible(False)
ax.spines['bottom'].set_color('#D3DEE3')
ax.tick_params(length=0, pad=10)
fig.tight_layout()
for suffix in ['png', 'svg']:
    fig.savefig(output_dir / f'adjusted_health_beliefs_coefficients.{suffix}', dpi=200,
                bbox_inches='tight', pad_inches=0.12)
plt.close(fig)
print('Created grouped means and coefficient figures; values come from cleaned data and existing HC3 results.')
