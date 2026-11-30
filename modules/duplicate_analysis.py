def get_duplicate_overview(df):
    """Return an overview of duplicate rows."""

    total_rows = len(df)
    duplicate_count = int(df.duplicated().sum())

    duplicate_percentage = (
        duplicate_count / total_rows * 100
        if total_rows > 0 else 0
    )

    return {
        "total_rows": total_rows,
        "duplicate_rows": duplicate_count,
        "unique_rows": total_rows - duplicate_count,
        "duplicate_percentage": round(
            duplicate_percentage, 2
        )
    }

def get_duplicate_records(df):
    """Return duplicate rows, including subsequent occurrences."""

    return df[df.duplicated(keep="first")].copy()

def remove_duplicate_rows(df):
    """Return a new DataFrame with duplicate rows removed."""

    return df.drop_duplicates().copy()