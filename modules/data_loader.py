import pandas as pd
from io import BytesIO

def load_dataset(uploaded_file):
    """
    Load a CSV or Excel file into a Pandas DataFrame.

    Parameters:
        uploaded_file: File uploaded through Streamlit.

    Returns:
        pd.DataFrame: Loaded dataset.
    """

    file_name = uploaded_file.name.lower()

    if file_name.endswith(".csv"):

        try:
            df = pd.read_csv(
                BytesIO(uploaded_file.getvalue())
            )

        except UnicodeDecodeError:

            df = pd.read_csv(
                BytesIO(uploaded_file.getvalue()),
                encoding="latin-1"
            )

    elif file_name.endswith(".xlsx"):

        df = pd.read_excel(
            BytesIO(uploaded_file.getvalue()),
            engine="openpyxl"
        )

    else:

        raise ValueError(
            "Unsupported file format. Please upload CSV or XLSX."
        )

    if df.empty:
        raise ValueError("The uploaded dataset is empty.")

    if df.columns.duplicated().any():
        raise ValueError(
            "The dataset contains duplicate column names."
        )

    return df