import streamlit as st
import hashlib
import pandas as pd
from modules.data_loader import load_dataset
from modules.data_profiler import profile_dataset
from modules.missing_values import get_missing_value_overview, get_missing_value_summary, create_missing_value_chart
from modules.outlier_detection import detect_outliers_iqr, detect_outliers_zscore, compare_outlier_methods, create_outlier_boxplots
from modules.duplicate_analysis import get_duplicate_overview, get_duplicate_records, remove_duplicate_rows
from modules.visualisation import create_histogram, create_boxplot, create_bar_chart, create_correlation_heatmap, create_scatter_plot
from modules.data_cleaning import handle_missing_values, remove_duplicates, handle_outliers
from modules.eda_report import generate_eda_report

@st.cache_data(show_spinner=False)
def cached_eda_report(df, file_name, cleaning_history):
    return generate_eda_report(
        df,
        file_name,
        cleaning_history=cleaning_history
    )

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Data Detective",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. CUSTOM STYLING
# ==========================================

st.markdown("""
<style>

    .main {
        background-color: #F8FAFC;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    h1 {
        color: #1E293B;
        font-weight: 700;
    }

    .subtitle {
        color: #64748B;
        font-size: 16px;
    }

    [data-testid="stMetric"] {
        background-color: var(--secondary-background-color);
        padding: 18px;
        border-radius: 12px;
        border: 1px solid var(--border-color);
    }

</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. SESSION STATE
# ==========================================

if "df" not in st.session_state:
    st.session_state.df = None

if "file_name" not in st.session_state:
    st.session_state.file_name = None

if "upload_hash" not in st.session_state:
    st.session_state.upload_hash = None

if "cleaned_df" not in st.session_state:
    st.session_state.cleaned_df = None

if "cleaning_history" not in st.session_state:
    st.session_state.cleaning_history = []

# ==========================================
# 4. SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🔎 Data Detective")
    st.caption("Your AI-powered data analysis companion")

    st.divider()

    st.subheader("Navigation")

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Data Overview",
            "Data Quality",
            "Data Cleaning",
            "Visual Analytics",
            "EDA Report"
        ],
        label_visibility="collapsed",
        key="navigation"
    )

    st.divider()

    st.caption("Data Detective v0.2.0")

# ==========================================
# 5. TRACK SIDEBAR PAGE CHANGES
# ==========================================

# The scroll reset itself is rendered at the very end of the app,
# after the selected page's content has been created.
if "previous_page" not in st.session_state:
    st.session_state.previous_page = page
    page_changed = False
else:
    page_changed = st.session_state.previous_page != page
    st.session_state.previous_page = page

# ==========================================
# 6. FILE UPLOAD
# ==========================================

st.subheader("Upload Your Dataset")

st.write(
    "Upload a CSV or Excel file to begin exploring your data."
)

uploaded_file = st.file_uploader(
    "Choose a file",
    type=["csv", "xlsx"],
    help="Supported formats: CSV and Excel (.xlsx)"
)

# ==========================================
# 7. LOAD DATASET
# ==========================================

if uploaded_file is not None:

    try:

        file_bytes = uploaded_file.getvalue()

        current_hash = hashlib.md5(
            file_bytes
        ).hexdigest()

        # Load only when a new or different file is uploaded
        if current_hash != st.session_state.upload_hash:

            uploaded_file.seek(0)

            df = load_dataset(uploaded_file)

            st.session_state.df = df
            st.session_state.file_name = uploaded_file.name
            st.session_state.upload_hash = current_hash
            st.session_state.cleaned_df = df.copy()
            st.session_state.cleaning_history = []

    except Exception as e:

        st.session_state.df = None
        st.session_state.file_name = None
        st.session_state.upload_hash = None
        st.session_state.cleaned_df = None

        st.error(
            f"Unable to process the uploaded file: {e}"
        )

# Retrieve the stored dataset
df = st.session_state.df

# Initialise the working dataset if necessary
if df is not None and st.session_state.cleaned_df is None:
    st.session_state.cleaned_df = df.copy()

# ==========================================
# 8. DASHBOARD PAGE
# ==========================================

if page == "Dashboard":

    st.title("🔎 Data Detective")

    st.markdown(
        '<p class="subtitle">'
        'Explore your data. Discover patterns. Uncover insights.'
        '</p>',
        unsafe_allow_html=True
    )

    st.divider()

    st.subheader("Welcome to Data Detective")

    st.write(
        "Your interactive data analysis companion. "
        "Upload a dataset to explore its structure, "
        "identify data quality issues and discover "
        "meaningful patterns."
    )

    if df is not None:

        st.success(
            f"Successfully uploaded: {st.session_state.file_name}"
        )

        st.subheader("Dataset Summary")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Rows",
                f"{len(df):,}"
            )

        with col2:
            st.metric(
                "Total Columns",
                f"{len(df.columns):,}"
            )

        with col3:
            memory_usage = (
                df.memory_usage(deep=True).sum() / 1024**2
            )

            st.metric(
                "Memory Usage",
                f"{memory_usage:.2f} MB"
            )

        with col4:
            st.metric(
                "Duplicate Rows",
                f"{df.duplicated().sum():,}"
            )
        st.divider()

        # Data Quality Score
        missing_overview = get_missing_value_overview(df)
        duplicate_overview = get_duplicate_overview(df)

        quality_score = 100 - (
            missing_overview["missing_percentage"]
            + duplicate_overview["duplicate_percentage"]
        ) / 2

        quality_score = max(0, min(100, quality_score))

        st.subheader("Data Quality Score")

        col1, col2 = st.columns([1, 3])

        with col1:
            st.metric(
                "Quality Score",
                f"{quality_score:.1f}/100"
            )

        with col2:
            st.progress(
                quality_score / 100
            )

            st.caption(
                "Calculated based on missing values and duplicate rows."
            )
        st.divider()

        # Dataset Insights
        st.subheader("Dataset Insights")

        profile = profile_dataset(df)

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            missing_count = missing_overview["total_missing_values"]

            st.metric(
                "Missing Values",
                f"{missing_count:,}"
            )

            if missing_count > 0:
                st.caption("⚠️ Missing values detected")
            else:
                st.caption("✅ No missing values")

        with col2:

            duplicate_count = duplicate_overview["duplicate_rows"]

            st.metric(
                "Duplicate Records",
                f"{duplicate_count:,}"
            )

            if duplicate_count > 0:
                st.caption("⚠️ Duplicates detected")
            else:
                st.caption("✅ No duplicates")

        with col3:

            st.metric(
                "Numerical Columns",
                len(profile["column_types"]["numerical"])
            )

        with col4:

            st.metric(
                "Categorical Columns",
                len(profile["column_types"]["categorical"])
            )

    else:

        st.info(
            "👈 Upload a CSV or Excel dataset using the sidebar "
            "to get started."
        )

    st.divider()

    st.subheader("Explore Data Detective")

    st.write("Choose a section to explore your dataset.")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 📊 Data Overview")

        st.write(
            "Understand your dataset's structure, "
            "column information and descriptive statistics."
        )

        st.button(
            "Explore Data Overview →",
            use_container_width=True,
            on_click=lambda: st.session_state.update(
                {"navigation": "Data Overview"}
            )
        )

    with col2:
        st.markdown("### 👌 Data Quality")

        st.write(
            "Identify missing values, duplicate records "
            "and potential outliers."
        )

        st.button(
            "Explore Data Quality →",
            use_container_width=True,
            on_click=lambda: st.session_state.update(
                {"navigation": "Data Quality"}
            )
        )

    with col3:
        st.markdown("### 🧹 Data Cleaning")

        st.write(
            "Clean your dataset by handling missing values, "
            "removing duplicates and managing outliers."
        )

        st.button(
            "Explore Data Cleaning →",
            use_container_width=True,
            on_click=lambda: st.session_state.update(
                {"navigation": "Data Cleaning"}
            )
        )
        
    st.write("")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📈 Visual Analytics")

        st.write(
            "Discover patterns and relationships "
            "through interactive charts."
        )
        
        st.button(
            "Explore Visual Analytics →",
            use_container_width=True,
            on_click=lambda: st.session_state.update(
                {"navigation": "Visual Analytics"}
            )
        )

    with col2:
        st.markdown("### 📑 EDA Report")

        st.write(
            "Generate a downloadable exploratory data analysis report "
            "with statistical summaries, visualisations and AI-powered "
            "insights. Report generation may take a few moments."
        )

        st.button(
            "Generate EDA Report →",
            use_container_width=True,
            on_click=lambda: st.session_state.update(
                {"navigation": "EDA Report"}
            )
        )

# ==========================================
# 9. DATA OVERVIEW PAGE
# ==========================================

elif page == "Data Overview":

    st.title("📊 Data Overview")

    st.write(
        "Explore the structure and statistical characteristics "
        "of your dataset."
    )

    st.divider()

    if df is not None:

        # Dataset Selection
        dataset_option = st.selectbox(
            "Select Dataset",
            ["Original Dataset", "Cleaned Dataset"],
            key="overview_dataset_selection"
        )

        if dataset_option == "Original Dataset":
            selected_df = df
        else:
            selected_df = st.session_state.cleaned_df

        st.caption(f"Currently viewing: {dataset_option}")

        # Dataset profiling
        profile = profile_dataset(selected_df)

        # --------------------------------------
        # Dataset Overview
        # --------------------------------------

        st.subheader("Dataset Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Rows",
                f"{profile['overview']['total_rows']:,}"
            )

        with col2:
            st.metric(
                "Total Columns",
                f"{profile['overview']['total_columns']:,}"
            )

        with col3:
            st.metric(
                "Memory Usage",
                f"{profile['overview']['memory_usage_mb']:.2f} MB"
            )

        with col4:
            st.metric(
                "Duplicate Rows",
                f"{profile['overview']['duplicate_rows']:,}"
            )

        st.divider()

        # --------------------------------------
        # Column Classification
        # --------------------------------------

        st.subheader("Column Classification")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Numerical",
                len(profile["column_types"]["numerical"])
            )

        with col2:
            st.metric(
                "Categorical",
                len(profile["column_types"]["categorical"])
            )

        with col3:
            st.metric(
                "Datetime",
                len(profile["column_types"]["datetime"])
            )

        st.divider()

        # --------------------------------------
        # Dataset Preview
        # --------------------------------------

        st.subheader("Dataset Preview")

        st.dataframe(
            selected_df.head(20),
            width="stretch",
            hide_index=True
        )

        # --------------------------------------
        # Column Information
        # --------------------------------------

        st.subheader("Column Information")

        st.dataframe(
            profile["column_summary"],
            width="stretch",
            hide_index=True
        )

        # --------------------------------------
        # Descriptive Statistics
        # --------------------------------------

        st.subheader("Descriptive Statistics")

        if not profile["descriptive_statistics"].empty:

            st.dataframe(
                profile["descriptive_statistics"],
                width="stretch"
            )

        else:

            st.info(
                "No numerical columns available."
            )

    else:

        st.info(
            "Please upload a dataset using the sidebar "
            "to view its overview."
        )


# ==========================================
# 10. DATA QUALITY PAGE
# ==========================================

elif page == "Data Quality":

    st.title("👌 Data Quality")

    st.write(
        "Identify potential data quality issues "
        "and examine your dataset."
    )

    st.divider()

    if df is not None:

        # Dataset Selection
        dataset_option = st.selectbox(
            "Select Dataset",
            ["Original Dataset", "Cleaned Dataset"],
            key="quality_dataset_selection"
        )

        if dataset_option == "Original Dataset":
            selected_df = df
        else:
            selected_df = st.session_state.cleaned_df

        st.caption(f"Currently viewing: {dataset_option}")

        # ======================================
        # MISSING VALUE ANALYSIS
        # ======================================

        st.subheader("Missing Value Analysis")

        missing_overview = get_missing_value_overview(selected_df)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Missing Values",
                f"{missing_overview['total_missing_values']:,}"
            )

        with col2:
            st.metric(
                "Missing Percentage",
                f"{missing_overview['missing_percentage']:.2f}%"
            )

        with col3:
            st.metric(
                "Affected Columns",
                missing_overview["columns_with_missing_values"]
            )

        missing_chart = create_missing_value_chart(selected_df)

        if missing_chart is not None:

            st.plotly_chart(
                missing_chart,
                width="stretch"
            )

        else:

            st.success(
                "No missing values found in this dataset."
            )

        st.write("Missing Value Details")

        st.dataframe(
            get_missing_value_summary(selected_df),
            width="stretch",
            hide_index=True
        )

        st.divider()

        # ======================================
        # OUTLIER ANALYSIS
        # ======================================

        st.subheader("Outlier Analysis")

        outlier_comparison = compare_outlier_methods(selected_df)

        if outlier_comparison.empty:

            st.info(
                "No numerical columns available for outlier analysis."
            )

        else:

            total_iqr_outliers = outlier_comparison[
                "Outlier Count_IQR"
            ].sum()

            total_zscore_outliers = outlier_comparison[
                "Outlier Count_Z-score"
            ].sum()

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Potential Outliers (IQR)",
                    f"{total_iqr_outliers:,}"
                )

            with col2:
                st.metric(
                    "Potential Outliers (Z-score)",
                    f"{total_zscore_outliers:,}"
                )

            st.write("Outlier Detection Comparison")

            st.dataframe(
                outlier_comparison,
                width="stretch",
                hide_index=True
            )

            st.write("Outlier Distribution")

            outlier_chart = create_outlier_boxplots(selected_df)

            if outlier_chart is not None:

                st.plotly_chart(
                    outlier_chart,
                    width="stretch"
                )

        st.divider()

        # ======================================
        # DUPLICATE DATA ANALYSIS
        # ======================================

        st.subheader("Duplicate Data Analysis")

        duplicate_overview = get_duplicate_overview(selected_df)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Total Duplicate Rows",
                f"{duplicate_overview['duplicate_rows']:,}"
            )

        with col2:
            st.metric(
                "Unique Rows",
                f"{duplicate_overview['unique_rows']:,}"
            )

        with col3:
            st.metric(
                "Duplicate Percentage",
                f"{duplicate_overview['duplicate_percentage']:.2f}%"
            )

        duplicate_records = get_duplicate_records(selected_df)

        if not duplicate_records.empty:

            st.write("Duplicate Records")

            st.dataframe(
                duplicate_records,
                width="stretch",
                hide_index=True
            )

            with st.expander(
                "Preview Dataset After Removing Duplicates"
            ):

                cleaned_df = remove_duplicate_rows(selected_df)

                st.metric(
                    "Rows After Removing Duplicates",
                    f"{len(cleaned_df):,}"
                )

                st.dataframe(
                    cleaned_df.head(20),
                    width="stretch",
                    hide_index=True
                )

        else:

            st.success(
                "No duplicate rows found."
            )

    else:

        st.info(
            "Please upload a dataset using the sidebar "
            "to perform data quality analysis."
        )

# ==========================================
# 11. DATA CLEANING PAGE
# ==========================================

elif page == "Data Cleaning":

    st.title("🧹 Data Cleaning")

    st.write(
        "Clean your dataset while preserving the original uploaded data."
    )

    st.divider()

    if df is not None:

        cleaned_df = st.session_state.cleaned_df

        st.subheader("Dataset Status")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Original Dataset",
                f"{len(df):,} rows × {len(df.columns):,} columns"
            )

        with col2:
            st.metric(
                "Working Dataset",
                f"{len(cleaned_df):,} rows × {len(cleaned_df.columns):,} columns"
            )

        st.info(
            "The original dataset is preserved. "
            "Cleaning operations will be applied to the working dataset."
        )

        st.divider()

        st.subheader("Missing Value Handling")

        # Identify columns containing missing values
        missing_columns = cleaned_df.columns[
            cleaned_df.isna().any()
        ].tolist()

        if missing_columns:

            st.write(
                "Select a method and the columns you want to clean."
            )

            method = st.selectbox(
                "Cleaning Method",
                [
                    "Remove rows",
                    "Remove columns",
                    "Mean",
                    "Median",
                    "Mode",
                    "Custom Value"
                ],
                key="missing_cleaning_method"
            )

            # Restrict mean and median to numerical columns
            if method in ["Mean", "Median"]:

                available_columns = [
                    column for column in missing_columns
                    if pd.api.types.is_numeric_dtype(cleaned_df[column])
                ]

            else:

                available_columns = missing_columns

            if available_columns:

                selected_columns = st.multiselect(
                    "Select Columns",
                    available_columns,
                    key="missing_cleaning_columns"
                )

                fill_value = None

                if method == "Custom Value":

                    fill_value = st.text_input(
                        "Enter Custom Value",
                        placeholder="e.g. 0 or Unknown",
                        key="missing_custom_value"
                    )

                if st.button(
                    "Apply Cleaning",
                    key="apply_missing_cleaning"
                ):

                    if not selected_columns:

                        st.warning(
                            "Please select at least one column."
                        )

                    elif method == "Custom Value" and not fill_value.strip():

                        st.warning(
                            "Please enter a custom value."
                        )

                    else:

                        try:

                            # Capture the dataset status before cleaning
                            rows_before = len(cleaned_df)
                            columns_before = len(cleaned_df.columns)
                            missing_before = int(
                                cleaned_df[selected_columns].isna().sum().sum()
                            )

                            # Capture dataset status before cleaning
                            rows_before = len(cleaned_df)
                            columns_before = len(cleaned_df.columns)
                            missing_before = int(
                                cleaned_df[selected_columns].isna().sum().sum()
                            )

                            # Apply missing value handling
                            cleaned_df = handle_missing_values(
                                cleaned_df,
                                selected_columns,
                                method,
                                fill_value
                            )

                            # Calculate cleaning impact
                            if method == "Remove rows":
                                impact = f"{rows_before - len(cleaned_df):,} rows removed"

                            elif method == "Remove columns":
                                impact = f"{columns_before - len(cleaned_df.columns):,} columns removed"

                            else:
                                impact = f"{missing_before:,} missing values handled"

                            # Record cleaning operation
                            st.session_state.cleaning_history.append({
                                "Time": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
                                "Operation": "Missing Value Handling",
                                "Details": f"{method} | Columns: {', '.join(selected_columns)}",
                                "Impact": impact
                            })

                            st.session_state.cleaned_df = cleaned_df
                            st.rerun()

                            st.success(
                                "Missing value cleaning applied successfully!"
                            )

                        except Exception as e:

                            st.error(
                                f"Unable to clean the selected columns: {e}"
                            )

            else:

                st.info(
                    "No numerical columns with missing values are available."
                )

        else:

            st.success(
                "No missing values found in the working dataset."
            )

        # ======================================
        # DUPLICATE REVIEW AND REMOVAL
        # ======================================

        st.divider()

        st.subheader("Duplicate Row Review")

        # Identify all rows belonging to duplicate groups
        duplicate_mask = cleaned_df.duplicated(keep=False)

        # Count subsequent duplicate occurrences
        duplicate_count = int(
            cleaned_df.duplicated(keep="first").sum()
        )

        # Identify positions of all rows in duplicate groups
        duplicate_positions = [
            i for i, is_duplicate in enumerate(duplicate_mask)
            if is_duplicate
        ]

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Duplicate Rows",
                f"{duplicate_count:,}"
            )

        with col2:
            st.metric(
                "Rows in Duplicate Groups",
                f"{len(duplicate_positions):,}"
            )

        with col3:
            st.metric(
                "Rows Before Cleaning",
                f"{len(cleaned_df):,}"
            )

        if duplicate_count > 0:

            st.info(
                "Review the records below before removing duplicates. "
                "Rows are initially marked for removal when they are "
                "subsequent occurrences of an identical record. "
                "You can change the selections before applying cleaning."
            )

            # Prepare duplicate records for review
            duplicate_review_df = cleaned_df.iloc[
                duplicate_positions
            ].copy().reset_index(drop=True)

            # Add original row numbers (1-based)
            duplicate_review_df.insert(
                0,
                "Row Number",
                [position + 1 for position in duplicate_positions]
            )

            # Mark subsequent duplicate occurrences for removal
            duplicate_review_df.insert(
                0,
                "Remove?",
                [
                    bool(cleaned_df.duplicated(
                        keep="first"
                    ).iloc[position])
                    for position in duplicate_positions
                ]
            )

            st.write(
                "### Review Duplicate Records"
            )

            st.caption(
                "Edit the Remove? checkbox to decide which rows "
                "you want to remove. Unchecked rows will be retained."
            )

            edited_duplicate_df = st.data_editor(
                duplicate_review_df,
                width="stretch",
                hide_index=True,
                disabled=["Row Number"],
                column_config={
                    "Remove?": st.column_config.CheckboxColumn(
                        "Remove?",
                        help="Select this row if you want to remove it.",
                        default=False
                    ),
                    "Row Number": st.column_config.NumberColumn(
                        "Original Row Number",
                        format="%d",
                        help="Row position in the current working dataset."
                    )
                },
                key=(
                    f"duplicate_review_{len(cleaned_df)}_"
                    f"{len(cleaned_df.columns)}"
                )
            )

            # Count selected rows
            selected_rows = edited_duplicate_df[
                edited_duplicate_df["Remove?"]
            ]

            selected_count = len(selected_rows)

            st.write(
                f"**Rows selected for removal: {selected_count:,}**"
            )

            if selected_count > 0:

                if st.button(
                    f"Remove Selected Rows ({selected_count:,})",
                    key="remove_selected_duplicates",
                    type="primary"
                ):

                    try:

                        # Get original row positions to remove
                        positions_to_remove = set(
                            selected_rows["Row Number"].astype(int) - 1
                        )

                        # Keep all rows except selected positions
                        keep_mask = [
                            i not in positions_to_remove
                            for i in range(len(cleaned_df))
                        ]

                        rows_before = len(cleaned_df)

                        cleaned_df = cleaned_df.iloc[
                            keep_mask
                        ].copy()

                        removed_count = (
                            rows_before - len(cleaned_df)
                        )

                        # Record cleaning operation
                        st.session_state.cleaning_history.append({
                            "Time": pd.Timestamp.now().strftime(
                                "%Y-%m-%d %H:%M:%S"
                            ),
                            "Operation": "Duplicate Removal",
                            "Details": (
                                "Manually selected duplicate rows | "
                                f"Original row numbers: "
                                f"{', '.join(map(str, sorted(
                                    positions_to_remove
                                ) if False else sorted(
                                    position + 1
                                    for position in positions_to_remove
                                )))}"
                            ),
                            "Impact": (
                                f"{removed_count:,} rows removed"
                            )
                        })

                        st.session_state.cleaned_df = cleaned_df

                        st.rerun()

                    except Exception as e:

                        st.error(
                            f"Unable to remove selected rows: {e}"
                        )

            else:

                st.info(
                    "No rows are selected for removal. "
                    "All duplicate records will remain in your dataset."
                )

        else:

            st.success(
                "No duplicate rows found in the working dataset."
            )

        # ======================================
        # OUTLIER HANDLING
        # ======================================

        st.divider()

        st.subheader("Outlier Handling")

        numerical_columns = cleaned_df.select_dtypes(
            include=["number"]
        ).columns.tolist()

        if numerical_columns:

            detection_method = st.selectbox(
                "Outlier Detection Method",
                ["IQR", "Z-score"],
                key="cleaning_outlier_method"
            )

            cleaning_method = st.selectbox(
                "Cleaning Action",
                ["Remove rows", "Cap values"],
                key="cleaning_outlier_action"
            )

            selected_outlier_columns = st.multiselect(
                "Select Numerical Columns",
                numerical_columns,
                key="cleaning_outlier_columns"
            )

            threshold = 3.0

            if detection_method == "Z-score":

                threshold = st.number_input(
                    "Z-score Threshold",
                    min_value=0.1,
                    value=3.0,
                    step=0.5,
                    key="cleaning_zscore_threshold"
                )

            if st.button(
                "Apply Outlier Handling",
                key="apply_outlier_cleaning"
            ):

                if not selected_outlier_columns:

                    st.warning(
                        "Please select at least one numerical column."
                    )

                else:

                    try:

                        cleaned_df, affected_count = handle_outliers(
                            cleaned_df,
                            selected_outlier_columns,
                            detection_method,
                            cleaning_method,
                            threshold
                        )

                        # Calculate cleaning impact
                        if cleaning_method == "Remove rows":
                            impact = f"{affected_count:,} rows removed"
                        else:
                            impact = f"{affected_count:,} values capped"

                        # Record cleaning operation
                        st.session_state.cleaning_history.append({
                            "Time": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "Operation": "Outlier Handling",
                            "Details": (
                                f"{detection_method} | {cleaning_method} | "
                                f"Columns: {', '.join(selected_outlier_columns)}"
                            ),
                            "Impact": impact
                        })

                        st.session_state.cleaned_df = cleaned_df
                        st.rerun()

                        if cleaning_method == "Remove rows":

                            st.success(
                                f"Successfully removed {affected_count:,} rows containing outliers."
                            )

                        else:

                            st.success(
                                f"Successfully capped {affected_count:,} outlier values."
                            )

                    except Exception as e:

                        st.error(
                            f"Unable to handle outliers: {e}"
                        )

        else:
            st.info(
                "No numerical columns are available for outlier handling."
            )

        # ======================================
        # CLEANING HISTORY
        # ======================================

        st.divider()
        st.subheader("Cleaning History")

        if st.session_state.cleaning_history:

            history_df = pd.DataFrame(
                st.session_state.cleaning_history
            )

            st.dataframe(
                history_df,
                width="stretch",
                hide_index=True
            )

            st.divider()

            st.subheader("Download Cleaning History")

            col1, col2 = st.columns(2)

            with col1:

                csv_history = history_df.to_csv(
                    index=False
                ).encode("utf-8-sig")

                st.download_button(
                    label="Download History as CSV",
                    data=csv_history,
                    file_name="cleaning_history.csv",
                    mime="text/csv",
                    use_container_width=True
                )

            with col2:

                from io import BytesIO

                excel_buffer = BytesIO()

                with pd.ExcelWriter(
                    excel_buffer,
                    engine="openpyxl"
                ) as writer:

                    history_df.to_excel(
                        writer,
                        index=False,
                        sheet_name="Cleaning History"
                    )

                st.download_button(
                    label="Download History as Excel",
                    data=excel_buffer.getvalue(),
                    file_name="cleaning_history.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )

        else:

            st.info("No cleaning operations have been performed yet.")
            
        # Display current cleaning results
        st.divider()

        st.subheader("Current Working Dataset")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Total Rows",
                f"{len(cleaned_df):,}"
            )

        with col2:
            st.metric(
                "Total Columns",
                f"{len(cleaned_df.columns):,}"
            )

        with col3:
            st.metric(
                "Remaining Missing Values",
                f"{cleaned_df.isna().sum().sum():,}"
            )

        st.dataframe(
            cleaned_df.head(20),
            width="stretch",
            hide_index=True
        )

        # ======================================
        # DOWNLOAD CLEANED DATASET
        # ======================================

        st.divider()

        st.subheader("Download Cleaned Dataset")

        col1, col2 = st.columns(2)

        with col1:

            csv_data = cleaned_df.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                label="Download as CSV",
                data=csv_data,
                file_name="cleaned_dataset.csv",
                mime="text/csv",
                use_container_width=True
            )

        with col2:

            from io import BytesIO

            excel_buffer = BytesIO()

            with pd.ExcelWriter(
                excel_buffer,
                engine="openpyxl"
            ) as writer:

                cleaned_df.to_excel(
                    writer,
                    index=False,
                    sheet_name="Cleaned Data"
                )

            st.download_button(
                label="Download as Excel",
                data=excel_buffer.getvalue(),
                file_name="cleaned_dataset.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

    else:

        st.info(
            "Please upload a dataset using the sidebar "
            "to start cleaning your data."
        )

# ==========================================
# 12. VISUAL ANALYTICS PAGE
# ==========================================

elif page == "Visual Analytics":

    st.title("📈 Visual Analytics")

    st.write(
        "Explore your dataset using interactive visualisations."
    )

    st.divider()

    if df is not None:
        # Dataset Selection
        dataset_option = st.selectbox(
            "Select Dataset",
            ["Original Dataset", "Cleaned Dataset"],
            key="visual_dataset_selection"
        )

        if dataset_option == "Original Dataset":
            selected_df = df
        else:
            selected_df = st.session_state.cleaned_df

        st.caption(f"Currently viewing: {dataset_option}")

        numerical_columns = (
            selected_df.select_dtypes(include=["number"]).columns.tolist()
        )

        categorical_columns = [
            column for column in selected_df.columns
            if column not in numerical_columns
        ]

        # --------------------------------------
        # Chart Selection
        # --------------------------------------

        st.subheader("Chart Configuration")

        chart_type = st.selectbox(
            "Select Visualisation Type",
            [
                "Histogram",
                "Box Plot",
                "Bar Chart",
                "Correlation Heatmap",
                "Scatter Plot"
            ]
        )

        st.divider()

        # ======================================
        # HISTOGRAM
        # ======================================

        if chart_type == "Histogram":

            st.subheader("Histogram")

            if numerical_columns:

                selected_column = st.selectbox(
                    "Select Numerical Column",
                    numerical_columns,
                    key="histogram_column"
                )

                fig = create_histogram(
                    selected_df,
                    selected_column
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:

                st.info(
                    "No numerical columns available for a histogram."
                )

        # ======================================
        # BOX PLOT
        # ======================================

        elif chart_type == "Box Plot":

            st.subheader("Box Plot")

            if numerical_columns:

                selected_column = st.selectbox(
                    "Select Numerical Column",
                    numerical_columns,
                    key="boxplot_column"
                )

                fig = create_boxplot(
                    selected_df,
                    selected_column
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:

                st.info(
                    "No numerical columns available for a box plot."
                )

        # ======================================
        # BAR CHART
        # ======================================

        elif chart_type == "Bar Chart":

            st.subheader("Bar Chart")

            if categorical_columns:

                selected_column = st.selectbox(
                    "Select Categorical Column",
                    categorical_columns,
                    key="bar_column"
                )

                fig = create_bar_chart(
                    selected_df,
                    selected_column
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:

                st.info(
                    "No categorical columns available for a bar chart."
                )

        # ======================================
        # CORRELATION HEATMAP
        # ======================================

        elif chart_type == "Correlation Heatmap":

            st.subheader("Correlation Heatmap")

            if len(numerical_columns) >= 2:

                fig = create_correlation_heatmap(selected_df)

                if fig is not None:

                    st.plotly_chart(
                        fig,
                        width="stretch"
                    )

            else:

                st.info(
                    "At least two numerical columns are required "
                    "to generate a correlation heatmap."
                )

        # ======================================
        # SCATTER PLOT
        # ======================================

        elif chart_type == "Scatter Plot":

            st.subheader("Scatter Plot")

            if len(numerical_columns) >= 2:

                col1, col2 = st.columns(2)

                with col1:

                    x_column = st.selectbox(
                        "X-axis",
                        numerical_columns,
                        index=0,
                        key="scatter_x"
                    )

                available_y_columns = [
                    column for column in numerical_columns
                    if column != x_column
                ]

                with col2:

                    y_column = st.selectbox(
                        "Y-axis",
                        available_y_columns,
                        key="scatter_y"
                    )

                color_column = None

                if categorical_columns:

                    color_options = [
                        "None"
                    ] + categorical_columns

                    selected_color = st.selectbox(
                        "Colour By (Optional)",
                        color_options,
                        key="scatter_color"
                    )

                    if selected_color != "None":
                        color_column = selected_color

                fig = create_scatter_plot(
                    selected_df,
                    x_column=x_column,
                    y_column=y_column,
                    color_column=color_column
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:

                st.info(
                    "At least two numerical columns are required "
                    "to generate a scatter plot."
                )

    else:

        st.info(
            "Please upload a dataset using the sidebar "
            "to start creating visualisations."
        )

# ==========================================
# 13. EDA REPORT PAGE
# ==========================================

elif page == "EDA Report":

    st.title("📑 EDA Report")
    st.write(
        "Generate a comprehensive exploratory data analysis report "
        "with statistical summaries, visualisations, AI-powered insights "
        "and actionable recommendations generated using Google Gemini. "
        "Report generation may take a few moments depending on model availability."
    )

    if st.session_state.df is None:
        st.info("Please upload a dataset first.")

    else:

        dataset_option = st.radio(
            "Select dataset",
            ["Original Dataset", "Cleaned Dataset"],
            horizontal=True
        )

        if dataset_option == "Original Dataset":
            report_df = st.session_state.df

        else:
            report_df = st.session_state.cleaned_df

        st.divider()

        st.subheader("Report Preview")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Rows", f"{len(report_df):,}")

        with col2:
            st.metric("Columns", f"{len(report_df.columns):,}")

        with col3:
            st.metric(
                "Missing Values",
                f"{report_df.isna().sum().sum():,}"
            )

        st.divider()

        st.subheader("Download Report")

        # Only use cleaning history for the Cleaned Dataset report
        cleaning_history = (
            st.session_state.cleaning_history
            if dataset_option == "Cleaned Dataset"
            else []
        )

        report_html = cached_eda_report(
            report_df,
            st.session_state.file_name,
            cleaning_history
        )

        report_filename = (
            st.session_state.file_name.rsplit(".", 1)[0]
            + "_EDA_Report.html"
        )

        st.download_button(
            label="Download EDA Report",
            data=report_html,
            file_name=report_filename,
            mime="text/html",
            use_container_width=True
        )

# ==========================================
# 14. RESET MAIN CONTENT SCROLL AFTER RENDER
# ==========================================

if page_changed:

    scroll_reset_html = """
    <script>
    (() => {

        const resetMainScroll = () => {

            const main = document.querySelector(
                '[data-testid="stMain"]'
            );

            if (main) {
                main.scrollTo({
                    top: 0,
                    behavior: 'instant'
                });
            }

        };

        requestAnimationFrame(() => {
            requestAnimationFrame(resetMainScroll);
        });

    })();
    </script>
    """

    st.html(
        scroll_reset_html,
        unsafe_allow_javascript=True
    )