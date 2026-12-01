import pandas as pd
import plotly.express as px

def detect_outliers_iqr(df):
    """Detect potential outliers in numerical columns using IQR."""

    numerical_df = df.select_dtypes(include=["number"])

    columns = [
        "Column Name",
        "Q1",
        "Q3",
        "IQR",
        "Lower Bound",
        "Upper Bound",
        "Outlier Count",
        "Outlier Percentage (%)"
    ]

    results = []

    for column in numerical_df.columns:

        Q1 = numerical_df[column].quantile(0.25)
        Q3 = numerical_df[column].quantile(0.75)

        IQR = Q3 - Q1

        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR

        outlier_mask = (
            (numerical_df[column] < lower_bound) |
            (numerical_df[column] > upper_bound)
        )

        outlier_count = outlier_mask.sum()

        results.append({
            "Column Name": column,
            "Q1": Q1,
            "Q3": Q3,
            "IQR": IQR,
            "Lower Bound": lower_bound,
            "Upper Bound": upper_bound,
            "Outlier Count": int(outlier_count),
            "Outlier Percentage (%)": round(
                outlier_count / len(numerical_df) * 100, 2
            ) if len(numerical_df) > 0 else 0
        })

    return pd.DataFrame(results, columns=columns)


def detect_outliers_zscore(df, threshold=3):
    """Detect potential outliers using the Z-score method."""

    numerical_df = df.select_dtypes(include=["number"])

    columns = [
        "Column Name",
        "Mean",
        "Standard Deviation",
        "Threshold",
        "Outlier Count",
        "Outlier Percentage (%)"
    ]

    results = []

    for column in numerical_df.columns:

        mean = numerical_df[column].mean()
        std = numerical_df[column].std()

        # Avoid division by zero for constant columns
        if std == 0 or pd.isna(std):
            outlier_count = 0
        else:
            z_scores = (
                (numerical_df[column] - mean) / std
            )

            outlier_count = (z_scores.abs() > threshold).sum()

        results.append({
            "Column Name": column,
            "Mean": mean,
            "Standard Deviation": std,
            "Threshold": threshold,
            "Outlier Count": int(outlier_count),
            "Outlier Percentage (%)": round(
                outlier_count / len(numerical_df) * 100, 2
            ) if len(numerical_df) > 0 else 0
        })

    return pd.DataFrame(results, columns=columns)


def compare_outlier_methods(df, threshold=3):
    """Compare IQR and Z-score outlier detection results."""

    iqr_results = detect_outliers_iqr(df)
    zscore_results = detect_outliers_zscore(
        df, threshold=threshold
    )

    comparison_columns = [
        "Column Name",
        "Outlier Count_IQR",
        "Outlier Percentage (%)_IQR",
        "Outlier Count_Z-score",
        "Outlier Percentage (%)_Z-score"
    ]

    if iqr_results.empty or zscore_results.empty:
        return pd.DataFrame(columns=comparison_columns)

    comparison = iqr_results[
        ["Column Name", "Outlier Count",
         "Outlier Percentage (%)"]
    ].merge(
        zscore_results[
            ["Column Name", "Outlier Count",
             "Outlier Percentage (%)"]
        ],
        on="Column Name",
        suffixes=("_IQR", "_Z-score")
    )

    return comparison


def create_outlier_boxplots(df):
    """Create box plots for all numerical columns."""

    numerical_df = df.select_dtypes(include=["number"])

    if numerical_df.empty:
        return None

    fig = px.box(
        numerical_df,
        y=numerical_df.columns.tolist(),
        title="Numerical Feature Outlier Analysis",
        points="outliers"
    )

    fig.update_layout(
        height=400,
        showlegend=False,
        yaxis_title="Value",
        xaxis_title="Numerical Features"
    )

    return fig