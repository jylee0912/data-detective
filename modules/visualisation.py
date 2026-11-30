import pandas as pd
import plotly.express as px

def create_histogram(df, column):
    """Create a histogram for a numerical column."""

    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found.")

    if not pd.api.types.is_numeric_dtype(df[column]):
        raise ValueError("Histogram requires a numerical column.")

    fig = px.histogram(
        df,
        x=column,
        title=f"Distribution of {column}",
        labels={column: column},
        marginal="box"
    )

    fig.update_layout(
        xaxis_title=column,
        yaxis_title="Frequency",
        bargap=0.1
    )

    return fig

def create_boxplot(df, column):
    """Create a box plot for a numerical column."""

    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found.")

    if not pd.api.types.is_numeric_dtype(df[column]):
        raise ValueError("Box plot requires a numerical column.")

    fig = px.box(
        df,
        y=column,
        title=f"Box Plot of {column}",
        points="outliers"
    )

    fig.update_layout(
        xaxis_title="",
        yaxis_title=column,
        showlegend=False
    )

    return fig

def create_bar_chart(df, column):
    """Create a bar chart showing category frequencies."""

    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found.")

    if pd.api.types.is_numeric_dtype(df[column]):
        raise ValueError("Bar chart requires a categorical column.")

    category_counts = (
        df[column]
        .fillna("Missing")
        .astype(str)
        .value_counts()
        .reset_index()
    )

    category_counts.columns = ["Category", "Count"]

    fig = px.bar(
        category_counts,
        x="Category",
        y="Count",
        title=f"Distribution of {column}",
        text="Count"
    )

    fig.update_layout(
        xaxis_title=column,
        yaxis_title="Frequency",
        showlegend=False
    )

    return fig

def create_correlation_heatmap(df):
    """Create a correlation heatmap for numerical columns."""

    numerical_df = df.select_dtypes(include=["number"])

    if numerical_df.shape[1] < 2:
        return None

    correlation_matrix = numerical_df.corr()

    fig = px.imshow(
        correlation_matrix,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Correlation Heatmap"
    )

    fig.update_layout(
        height=500
    )

    return fig

def create_scatter_plot(df, x_column, y_column, color_column=None):
    """Create a scatter plot to explore relationships between numerical columns."""

    for column in [x_column, y_column]:
        if column not in df.columns:
            raise ValueError(f"Column '{column}' not found.")

        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError(f"'{column}' must be numerical.")

    if color_column is not None and color_column not in df.columns:
        raise ValueError(f"Column '{color_column}' not found.")

    fig = px.scatter(
        df,
        x=x_column,
        y=y_column,
        color=color_column,
        title=f"{y_column} vs {x_column}",
        hover_data=df.columns.tolist()
    )

    fig.update_layout(
        xaxis_title=x_column,
        yaxis_title=y_column
    )

    return fig