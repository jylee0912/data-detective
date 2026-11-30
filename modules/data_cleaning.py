import pandas as pd

def handle_missing_values(df, columns, method, fill_value=None):
    """
    Handle missing values in selected columns.

    Returns a cleaned copy of the DataFrame.
    """

    cleaned_df = df.copy()

    if not columns:
        raise ValueError("Please select at least one column.")

    if method == "Remove rows":
        cleaned_df = cleaned_df.dropna(subset=columns)

    elif method == "Remove columns":
        cleaned_df = cleaned_df.drop(columns=columns)

    elif method == "Mean":
        for column in columns:
            cleaned_df[column] = cleaned_df[column].fillna(
                cleaned_df[column].mean()
            )

    elif method == "Median":
        for column in columns:
            cleaned_df[column] = cleaned_df[column].fillna(
                cleaned_df[column].median()
            )

    elif method == "Mode":
        for column in columns:
            mode_value = cleaned_df[column].mode()

            if not mode_value.empty:
                cleaned_df[column] = cleaned_df[column].fillna(
                    mode_value.iloc[0]
                )

    elif method == "Custom Value":
        if fill_value is None:
            raise ValueError("Please enter a custom value.")

        if all(
            pd.api.types.is_numeric_dtype(cleaned_df[column])
            for column in columns
        ):
            try:
                fill_value = float(fill_value)
            except ValueError:
                raise ValueError(
                    "Please enter a numerical value for the selected columns."
                )

        for column in columns:
            cleaned_df[column] = cleaned_df[column].fillna(fill_value)

    return cleaned_df

def remove_duplicates(df):
    """
    Remove duplicate rows from a DataFrame.

    Returns:
        cleaned_df: DataFrame with duplicates removed.
        removed_count: Number of duplicate rows removed.
    """

    cleaned_df = df.drop_duplicates().copy()

    removed_count = len(df) - len(cleaned_df)

    return cleaned_df, removed_count

def handle_outliers(df, columns, detection_method, cleaning_method, threshold=3):
    """
    Handle outliers in selected numerical columns.

    Returns:
        cleaned_df: Updated DataFrame.
        affected_count: Number of rows removed or values capped.
    """

    cleaned_df = df.copy()

    if not columns:
        raise ValueError("Please select at least one numerical column.")

    bounds = {}

    # Calculate outlier boundaries
    for column in columns:

        series = cleaned_df[column].dropna()

        if detection_method == "IQR":

            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)
            iqr = q3 - q1

            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr

        elif detection_method == "Z-score":

            mean = series.mean()
            std = series.std(ddof=0)

            if std == 0:
                lower_bound = float("-inf")
                upper_bound = float("inf")
            else:
                lower_bound = mean - threshold * std
                upper_bound = mean + threshold * std

        else:
            raise ValueError("Invalid outlier detection method.")

        bounds[column] = (lower_bound, upper_bound)

    if cleaning_method == "Remove rows":

        outlier_mask = pd.Series(False, index=cleaned_df.index)

        for column, (lower, upper) in bounds.items():

            column_mask = (
                (cleaned_df[column] < lower)
                | (cleaned_df[column] > upper)
            )

            outlier_mask |= column_mask.fillna(False)

        affected_count = int(outlier_mask.sum())

        cleaned_df = cleaned_df.loc[~outlier_mask].copy()

    elif cleaning_method == "Cap values":

        affected_count = 0

        for column, (lower, upper) in bounds.items():

            outlier_mask = (
                (cleaned_df[column] < lower)
                | (cleaned_df[column] > upper)
            )

            affected_count += int(outlier_mask.sum())

            cleaned_df[column] = cleaned_df[column].clip(
                lower=lower,
                upper=upper
            )

    else:
        raise ValueError("Invalid cleaning method.")

    return cleaned_df, affected_count