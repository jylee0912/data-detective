import pandas as pd

def get_dataset_overview(df):
    """Return basic information about a dataset."""

    return {
        "total_rows": df.shape[0],
        "total_columns": df.shape[1],
        "memory_usage_mb": df.memory_usage(deep=True).sum() / (1024 ** 2),
        "duplicate_rows": df.duplicated().sum()
    }

def classify_columns(df):
    """Classify columns into numerical, categorical and datetime."""

    datetime_columns = df.select_dtypes(
        include=["datetime", "datetimetz"]
    ).columns.tolist()

    numerical_columns = df.select_dtypes(
        include=["number"]
    ).columns.tolist()

    categorical_columns = [
        col for col in df.columns
        if col not in numerical_columns
        and col not in datetime_columns
    ]

    return {
        "numerical": numerical_columns,
        "categorical": categorical_columns,
        "datetime": datetime_columns
    }

def get_column_summary(df):
    """Return data type, missing values and unique values for each column."""

    summary = pd.DataFrame({
        "Data Type": df.dtypes.astype(str),
        "Non-Null Values": df.notna().sum(),
        "Missing Values": df.isna().sum(),
        "Missing Percentage (%)": (
            df.isna().mean() * 100
        ).round(2),
        "Unique Values": df.nunique()
    })

    return summary.reset_index(names="Column Name")

def get_descriptive_statistics(df):
    """Return descriptive statistics for numerical columns."""

    numerical_df = df.select_dtypes(include=["number"])

    if numerical_df.empty:
        return pd.DataFrame()

    return numerical_df.describe().T

def profile_dataset(df):
    """Generate a complete dataset profile."""

    return {
        "overview": get_dataset_overview(df),
        "column_types": classify_columns(df),
        "column_summary": get_column_summary(df),
        "descriptive_statistics": get_descriptive_statistics(df)
    }