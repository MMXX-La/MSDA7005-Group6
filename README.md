# COVID-19 risk perception across ten countries
MSDA7005 · Group 6

Open [Group6_Analysis.ipynb](Group6_Analysis.ipynb) to see our calculations and plots. We compare perceived infection risk across ten samples and examine how it relates to self-rated health and conspiracy beliefs.

## Run the notebook

1. Download and unzip this repository.
2. Open [ICSMP on OSF](https://osf.io/tfsza/) and go to **Data → Cleaned data**. Save `ICSMP_cleaned_data_v2.csv` beside the notebook. Use the full cleaned file, without the extra “nobots” filter.
3. From the extracted folder, run these commands in a Python 3.14 environment.

```bash
python -m pip install -r requirements.txt
python -m jupyterlab Group6_Analysis.ipynb
```

In JupyterLab, choose **Run → Run All Cells**. We used 11,066 responses for the plots of the survey data and 10,998 for the regression. Tables and figures are saved in `outputs/`. Keep the survey files and outputs on your computer.

Data source — [Azevedo et al. (2023), Scientific Data](https://doi.org/10.1038/s41597-023-02080-8).
