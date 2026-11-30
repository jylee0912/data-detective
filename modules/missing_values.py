import pandas as pd
import plotly.express as px

def get_missing_value_summary(df):
    """Calculate missing-value counts and percentages."""

    summary = pd.DataFrame({
        "Missing Values": df.isna().sum(),
        "Missing Percentage (%)": (
            df.isna().mean() * 100
        ).round(2)
    })

    summary = summary.sort_values(
        by="Missing Percentage (%)",
        ascending=False
    )

    return summary.reset_index(names="Column Name")

def get_columns_with_missing_values(df):
    """Return columns containing at least one missing value."""

    return df.columns[df.isna().any()].tolist()

def get_missing_value_overview(df):
    """Return overall missing-value information."""

    total_cells = df.size
    total_missing = df.isna().sum().sum()

    missing_percentage = (
        total_missing / total_cells * 100
        if total_cells > 0 else 0
    )

    return {
        "total_missing_values": int(total_missing),
        "total_cells": int(total_cells),
        "missing_percentage": round(missing_percentage, 2),
        "columns_with_missing_values": len(
            get_columns_with_missing_values(df)
        )
    }

def create_missing_value_chart(df):
    """Create a horizontal bar chart of missing-value percentages."""

    summary = get_missing_value_summary(df)

    # Only display columns containing missing values
    summary = summary[
        summary["Missing Values"] > 0
    ]

    if summary.empty:
        return None

    fig = px.bar(
        summary,
        x="Missing Percentage (%)",
        y="Column Name",
        orientation="h",
        text="Missing Percentage (%)",
        title="Missing Values by Column",
        labels={
            "Missing Percentage (%)": "Missing Values (%)",
            "Column Name": "Column"
        }
    )

    fig.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside"
    )

    fig.update_layout(
        yaxis={
            "categoryorder": "total ascending",
            "title": None,
            "automargin": True
        },
        xaxis={
            "range": [0, 100],
            "title": "Missing Values (%)"
        },
        showlegend=False,
        height=max(350, len(summary) * 35)
    )

    return fig