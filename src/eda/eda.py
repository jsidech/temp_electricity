import os 

import pandas as pd
import random
import altair as alt
import vl_convert
print(vl_convert.__version__)

import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "src" / "reading_merging_cleaning"))
from read_parquet import read_parquet_range

"""
We do a time based split of the data into training, validation, and testing sets. Our training set covers
2022-23, our validation 2024, and our testing on 2025-26. The training set is used for the EDA, with neither 
validation nor testing data being used in this file.

The EDA does allow for the user to change the data range of the data if needed.
"""
# scripts/eda/<this_file>.py -> parents[0]=eda, [1]=scripts, [2]=temp_electricity
#PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = Path.cwd()
RESULTS_DIR = PROJECT_ROOT / "results" / "eda"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

def read_and_format(start_year, start_month, end_year, end_month):
    df = read_parquet_range(start_year, start_month, end_year, end_month)
    df['date'] = pd.to_datetime(df['date'], format='%Y-%m-%d')
    df['Avg_Consumptions_Unit'] = df['total_consumption'] / df['premise_count']
    return df

def provincial_level_findings(df):
    # Calculate average consumption for each customer type × hour
    provincial_avg = df.groupby(['customer_type', 'date', 'hour', 'price_plan', 'is_public_holiday'])['Avg_Consumptions_Unit'].mean().reset_index()
    # Price plans by customer type
    ## Residential
    plot = (alt.Chart(provincial_avg)
            .mark_line()
            .encode(
                x=alt.X('hour:Q', title='Hour of Day'),
                y=alt.Y('Avg_Consumptions_Unit:Q', aggregate='mean', title='Average Consumption (kWh)'),
                color=alt.Color('price_plan:N', title='Price Plan'),
            ).transform_filter(
                (alt.datum.customer_type == 'Residential'))
    )
    
    plot.save(RESULTS_DIR / "provincial_mean_residential_by_price_plan.png", scale_factor = 2)

    ## SGS (Commerical, small businesses)
    plot = (alt.Chart(provincial_avg)
            .mark_line()
            .encode(
                x=alt.X('hour:Q', title='Hour of Day'),
                y=alt.Y('Avg_Consumptions_Unit:Q', aggregate='mean', title='Average Consumption (kWh)'),
                color=alt.Color('price_plan:N', title='Price Plan'),
            ).transform_filter(
                (alt.datum.customer_type == 'SGS <50kW'))
    )
    plot.save(RESULTS_DIR / "provincial_mean_sgs_by_price_plan.png", scale_factor = 2)

    ## Weekends vs Weekdays
    provincial_avg['day_of_week'] = provincial_avg['date'].dt.day_name()
    provincial_avg['is_weekend'] = provincial_avg['day_of_week'].isin(['Saturday', 'Sunday'])

    plot = (alt.Chart(provincial_avg)
            .mark_line()
            .encode(
                x=alt.X('hour:Q', title='Hour of Day'),
                y=alt.Y('Avg_Consumptions_Unit:Q', aggregate='mean', title='Average Consumption (kWh)'),
                color=alt.Color(
                    'is_weekend:N', 
                    title='Weekend vs Weekday',
                    scale=alt.Scale(domain=[True, False]),
                    legend=alt.Legend(labelExpr="datum.value == true ? 'Weekend' : 'Weekday'")
                ),
            ).transform_filter(
                alt.datum.customer_type == 'Residential')
    )
    plot.save(RESULTS_DIR / "provincial_mean_residential_by_weekend.png", scale_factor = 2)

    plot = (alt.Chart(provincial_avg)
            .mark_line()
            .encode(
                x=alt.X('hour:Q', title='Hour of Day'),
                y=alt.Y('Avg_Consumptions_Unit:Q', aggregate='mean', title='Average Consumption (kWh)'),
                color=alt.Color(
                    'is_weekend:N', 
                    title='Weekend vs Weekday',
                    scale=alt.Scale(domain=[True, False]),
                    legend=alt.Legend(labelExpr="datum.value == true ? 'Weekend' : 'Weekday'")
                ),
            ).transform_filter(
                alt.datum.customer_type == 'SGS <50kW')
    )
    plot.save(RESULTS_DIR / "provincial_mean_sgs_by_weekend.png", scale_factor = 2)

    ## Public holidays
    plot = (alt.Chart(provincial_avg)
            .mark_line()
            .encode(
                x=alt.X('hour:Q', title='Hour of Day'),
                y=alt.Y('Avg_Consumptions_Unit:Q', aggregate='mean', title='Average Consumption (kWh)'),
                color=alt.Color(
                    'is_public_holiday:N',
                    title='Public Holidays',
                    scale=alt.Scale(domain=[1, 0]),
                    legend=alt.Legend(labelExpr="datum.value == 1 ? 'Holiday' : 'Non-Holiday'")
                ),
            ).transform_filter(
                alt.datum.customer_type == 'Residential')
    )
    plot.save(RESULTS_DIR / "provincial_mean_residential_by_public_holiday.png", scale_factor = 2)

    plot = (alt.Chart(provincial_avg)
            .mark_line()
            .encode(
                x=alt.X('hour:Q', title='Hour of Day'),
                y=alt.Y('Avg_Consumptions_Unit:Q', aggregate='mean', title='Average Consumption (kWh)'),
                color=alt.Color(
                    'is_public_holiday:N',
                    title='Public Holidays',
                    scale=alt.Scale(domain=[1, 0]),
                    legend=alt.Legend(labelExpr="datum.value == 1 ? 'Holiday' : 'Non-Holiday'")
                ),
            ).transform_filter(
                alt.datum.customer_type == 'SGS <50kW')
    )
    plot.save(RESULTS_DIR / "provincial_mean_sgs_by_public_holiday.png", scale_factor = 2)

def main():
    # Read in data
    df = read_and_format(2022, 1, 2023, 12)
    # Let altair plot more than 5000 rows
    alt.data_transformers.enable("vegafusion")
    provincial_findings = provincial_level_findings(df)