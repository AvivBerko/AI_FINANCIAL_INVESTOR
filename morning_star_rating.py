import pandas as pd
import numpy as np


def calculate_star_ratings(df):
    """
    Takes a raw ETF DataFrame, adds Star Ratings, and returns the modified DataFrame.
    """
    print("... Calculating Morningstar-style ratings...")

    # Filter ETFs with needed data
    df_filtered = df.dropna(
        subset=['1 Year Return', '3 Year Return', '5 Year Return', 'Volatility (Annual STD)', 'Category']).copy()

    # Calculate Sharpe-like ratios
    df_filtered['Sharpe_1yr'] = df_filtered['1 Year Return'] / df_filtered['Volatility (Annual STD)']
    df_filtered['Sharpe_3yr'] = df_filtered['3 Year Return'] / df_filtered['Volatility (Annual STD)']
    df_filtered['Sharpe_5yr'] = df_filtered['5 Year Return'] / df_filtered['Volatility (Annual STD)']

    # Weighted composite score
    df_filtered['composite_score'] = (0.2 * df_filtered['Sharpe_1yr'] +
                                      0.3 * df_filtered['Sharpe_3yr'] +
                                      0.5 * df_filtered['Sharpe_5yr'])

    # Assign stars by percentile within Category
    def assign_stars(group):
        group = group.copy()
        group['rank'] = group['composite_score'].rank(pct=True)
        conditions = [
            group['rank'] >= 0.9,
            (group['rank'] >= 0.675) & (group['rank'] < 0.9),
            (group['rank'] >= 0.325) & (group['rank'] < 0.675),
            (group['rank'] >= 0.1) & (group['rank'] < 0.325),
            group['rank'] < 0.1,
        ]
        choices = [5, 4, 3, 2, 1]
        group['custom_star_rating'] = np.select(conditions, choices)
        return group

    df_rated = df_filtered.groupby('Category', group_keys=False).apply(assign_stars)

    # Merge back to original data to keep rows that might have been dropped (optional)
    # or just return the rated rows. Let's return the rated rows to be safe.
    return df_rated