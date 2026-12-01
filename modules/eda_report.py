import pandas as pd
from datetime import datetime
from modules.outlier_detection import detect_outliers_iqr, create_outlier_boxplots
from modules.missing_values import create_missing_value_chart
from modules.visualisation import create_correlation_heatmap, create_histogram, create_bar_chart
from modules.ai_insights import generate_ai_insights
import html

def generate_eda_report(df, file_name, cleaning_history=None):
    """
    Generate an HTML EDA report for a dataset.
    """

    # Cleaning history
    cleaning_history = cleaning_history or []

    cleaning_operations = {
        entry.get("Operation")
        for entry in cleaning_history
    }

    def get_cleaning_impact(operation):
        """Return the latest recorded impact for a cleaning operation."""
        for entry in reversed(cleaning_history):
            if entry.get("Operation") == operation:
                return entry.get("Impact", "Action recorded")

        return None

    # Dataset overview
    overview = pd.DataFrame({
        "Metric": [
            "File Name",
            "Number of Rows",
            "Number of Columns",
            "Duplicate Rows",
            "Total Missing Values"
        ],
        "Value": [
            file_name,
            f"{len(df):,}",
            f"{len(df.columns):,}",
            f"{df.duplicated().sum():,}",
            f"{df.isna().sum().sum():,}"
        ]
    })

    # Data types
    data_types = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values
    })

    # Missing values
    missing_values = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isna().sum().values,
        "Missing Percentage (%)": (
            df.isna().mean().values * 100
        ).round(2)
    })

    # Descriptive statistics
    # Numerical descriptive statistics
    numerical_df = df.select_dtypes(include=["number"])

    if not numerical_df.empty:
        numerical_stats = numerical_df.describe().transpose()
    else:
        numerical_stats = pd.DataFrame()

    # Categorical descriptive statistics
    categorical_df = df.select_dtypes(
        include=["object", "category", "string"]
    )

    if not categorical_df.empty:
        categorical_stats = categorical_df.describe().transpose()
    else:
        categorical_stats = pd.DataFrame()

    # Numerical statistics HTML
    if not numerical_stats.empty:
        numerical_stats_html = numerical_stats.to_html(
            classes="dataframe",
            border=0
        )
    else:
        numerical_stats_html = (
            "<p>No numerical columns available.</p>"
        )

    # Categorical statistics HTML
    if not categorical_stats.empty:
        categorical_stats_html = categorical_stats.to_html(
            classes="dataframe",
            border=0
        )
    else:
        categorical_stats_html = (
            "<p>No categorical columns available.</p>"
        )

    # Outlier analysis using IQR
    outlier_results = detect_outliers_iqr(df)

    # Duplicate analysis
    duplicate_count = int(df.duplicated().sum())

    # Data quality summary
    total_missing = int(df.isna().sum().sum())
    total_outliers = (
        int(outlier_results["Outlier Count"].sum())
        if not outlier_results.empty
        else 0
    )

    numerical_columns = len(
        df.select_dtypes(include=["number"]).columns
    )

    categorical_columns = len(
        df.select_dtypes(include=["object", "category", "bool"]).columns
    )

    quality_summary = pd.DataFrame({
        "Check": [
            "Missing Values",
            "Duplicate Rows",
            "Potential Outliers",
            "Numerical Columns",
            "Categorical Columns"
        ],
        "Result": [
            f"{total_missing:,} missing values found"
            if total_missing > 0 else "No missing values",
            f"{duplicate_count:,} duplicate rows found"
            if duplicate_count > 0 else "No duplicate rows",
            f"{total_outliers:,} potential outliers detected"
            if total_outliers > 0 else "No potential outliers detected",
            numerical_columns,
            categorical_columns
        ]
    })

    # Automatic data quality insights
    quality_insights = []

    # Missing value insights
    missing_by_column = df.isna().sum()

    for column, count in missing_by_column.items():

        if count > 0:

            percentage = (
                count / len(df) * 100
                if len(df) > 0 else 0
            )

            quality_insights.append(
                f"{column} contains {count:,} missing values "
                f"({percentage:.2f}% of rows). "
                f"Analyses involving this column may be affected, so consider an appropriate missing-value treatment before further analysis or modelling."
            )

    if total_missing == 0:
        quality_insights.append(
            "No missing values were detected in the dataset."
        )

    # Duplicate insights
    if duplicate_count > 0:

        duplicate_percentage = (
            duplicate_count / len(df) * 100
            if len(df) > 0 else 0
        )

        quality_insights.append(
            f"The dataset contains {duplicate_count:,} duplicate rows "
            f"({duplicate_percentage:.2f}%). "
            f"These records may lead to double-counting or biased analysis if they represent unintended duplicates. "
            f"Review them before deciding whether removal is appropriate."
        )

    else:
        quality_insights.append(
            "No duplicate rows were detected."
        )

    # Outlier insights
    for _, row in outlier_results.iterrows():

        if row["Outlier Count"] > 0:

            quality_insights.append(
                f"{row['Column Name']} contains "
                f"{row['Outlier Count']:,} potential outliers "
                f"({row['Outlier Percentage (%)']:.2f}%) "
                f"based on the IQR method. "
                f"These extreme values may influence statistical summaries and model performance. Investigate whether they represent genuine observations or data errors before deciding how to handle them."
            )

    if total_outliers == 0:
        quality_insights.append(
            "No potential outliers were detected using the IQR method."
        )

    # Track whether Plotly JavaScript has been included
    plotly_js_included = False

    # Missing value visualisation
    missing_chart = create_missing_value_chart(df)

    if missing_chart is not None:
        missing_chart_html = missing_chart.to_html(
            full_html=False,
            include_plotlyjs="cdn"
        )
        plotly_js_included = True
    else:
        missing_chart_html = "<p>No missing values found.</p>"

    # Outlier box plot visualisation
    outlier_chart = create_outlier_boxplots(df)

    if outlier_chart is not None:
        outlier_chart_html = outlier_chart.to_html(
            full_html=False,
            include_plotlyjs=(
                False if plotly_js_included else "cdn"
            )
        )
    else:
        outlier_chart_html = (
            "<p>No numerical columns available for outlier analysis.</p>"
        )

    # Correlation heatmap
    correlation_chart = create_correlation_heatmap(df)

    if correlation_chart is not None:
        correlation_chart_html = correlation_chart.to_html(
            full_html=False,
            include_plotlyjs=(
                False if plotly_js_included else "cdn"
            )
        )
        plotly_js_included = True
    else:
        correlation_chart_html = (
            "<p>At least two numerical columns are required "
            "for correlation analysis.</p>"
        )

    # Numerical distribution histograms
    histogram_html = ""

    numerical_columns = df.select_dtypes(
        include=["number"]
    ).columns

    for column in numerical_columns:

        histogram = create_histogram(df, column)

        histogram_html += histogram.to_html(
            full_html=False,
            include_plotlyjs=(False if plotly_js_included else "cdn")
        )

    # Categorical distribution charts
    categorical_chart_html = ""

    categorical_columns = df.select_dtypes(
        exclude=["number"]
    ).columns

    included_categorical_columns = [
        column for column in categorical_columns
        if df[column].nunique(dropna=True) <= 20
    ]

    for column in included_categorical_columns:

        chart = create_bar_chart(df, column)

        categorical_chart_html += chart.to_html(
            full_html=False,
            include_plotlyjs=(False if plotly_js_included else "cdn")
        )

    if not included_categorical_columns:
        categorical_chart_html = (
            "<p>No suitable categorical columns available "
            "for distribution analysis.</p>"
        )

    duplicate_summary = pd.DataFrame({
        "Metric": [
            "Total Duplicate Rows",
            "Duplicate Percentage (%)"
        ],
        "Value": [
            duplicate_count,
            round(
                duplicate_count / len(df) * 100, 2
            ) if len(df) > 0 else 0
        ]
    })

    # Automatic correlation insights
    correlation_insights = []

    numerical_df = df.select_dtypes(include=["number"])

    if numerical_df.shape[1] >= 2:

        correlation_matrix = numerical_df.corr()

        for i in range(len(correlation_matrix.columns)):

            for j in range(i + 1, len(correlation_matrix.columns)):

                column_1 = correlation_matrix.columns[i]
                column_2 = correlation_matrix.columns[j]

                correlation = correlation_matrix.iloc[i, j]

                if abs(correlation) >= 0.7:

                    strength = (
                        "strong positive"
                        if correlation > 0
                        else "strong negative"
                    )

                    correlation_insights.append(
                        f"{column_1} and {column_2} have a "
                        f"{strength} correlation "
                        f"(r = {correlation:.2f}). "
                        f"This indicates that the two variables tend to move "
                        f"{'in the same direction' if correlation > 0 else 'in opposite directions'}. "
                        f"However, correlation does not imply causation."
                    )

    if not correlation_insights:
        correlation_insights.append(
            "No strong correlations (|r| ≥ 0.7) were detected "
            "between numerical columns."
        )

    # Automatic distribution insights
    distribution_insights = []

    numerical_df = df.select_dtypes(include=["number"])

    for column in numerical_df.columns:

        values = numerical_df[column].dropna()

        if len(values) < 3:
            continue

        skewness = values.skew()

        if skewness > 1:
            distribution = "highly right-skewed"
        elif skewness > 0.5:
            distribution = "moderately right-skewed"
        elif skewness < -1:
            distribution = "highly left-skewed"
        elif skewness < -0.5:
            distribution = "moderately left-skewed"
        else:
            distribution = "approximately symmetric"

        interpretation = (
            "The distribution has a longer tail towards higher values."
            if skewness > 0.5
            else "The distribution has a longer tail towards lower values."
            if skewness < -0.5
            else "The distribution is relatively balanced around its centre."
        )

        mean_value = values.mean()
        median_value = values.median()

        distribution_insights.append(
            f"{column} has a {distribution} distribution "
            f"(skewness = {skewness:.2f}). "
            f"The mean is {mean_value:,.2f}, while the median is "
            f"{median_value:,.2f}. "
            f"{interpretation}"
        )

    if not distribution_insights:
        distribution_insights.append(
            "There are insufficient numerical data points "
            "to analyse distributions."
        )

    # Automatic categorical insights
    categorical_insights = []

    categorical_df = df.select_dtypes(
        include=["object", "category", "string"]
    )

    for column in categorical_df.columns:

        values = categorical_df[column].dropna()

        if len(values) == 0:
            continue

        value_counts = values.value_counts()
        total_values = len(values)

        dominant_category = value_counts.index[0]
        dominant_count = value_counts.iloc[0]
        dominant_percentage = dominant_count / total_values * 100

        unique_count = values.nunique()

        # Identify highly dominant categories
        if dominant_percentage >= 80:

            categorical_insights.append(
                f"{column} is dominated by '{dominant_category}', "
                f"which accounts for {dominant_percentage:.2f}% "
                f"of non-missing values. "
                f"This indicates a highly concentrated category distribution, which may affect comparisons between categories or model performance."
            )

        # Identify columns with many unique categories
        if unique_count > 20:

            categorical_insights.append(
                f"{column} contains {unique_count:,} unique categories "
                f"across {total_values:,} non-missing records,indicating high categorical diversity. "
                f"This may increase the complexity of category comparisons and require additional consideration when preparing categorical features for machine learning."
            )

        # Summarise the most frequent category
        if dominant_percentage < 80 and unique_count <= 20:

            categorical_insights.append(
                f"The most frequent category in {column} is "
                f"'{dominant_category}', appearing {dominant_count:,} times "
                f"({dominant_percentage:.2f}% of {total_values:,} "
                f"non-missing values)."
            )

    if not categorical_insights:
        categorical_insights.append(
            "No notable categorical distribution patterns "
            "were detected."
        )

    # Key findings summary
    key_findings = []

    # Dataset size
    key_findings.append(
        f"The dataset contains {len(df):,} rows "
        f"and {len(df.columns):,} columns."
    )

    # Missing values
    total_cells = len(df) * len(df.columns)

    missing_percentage = (
        total_missing / total_cells * 100
        if total_cells > 0 else 0
    )

    key_findings.append(
        f"{total_missing:,} missing values detected "
        f"({missing_percentage:.2f}% of all cells)."
    )

    # Duplicate records
    duplicate_percentage = (
        duplicate_count / len(df) * 100
        if len(df) > 0 else 0
    )

    key_findings.append(
        f"{duplicate_count:,} duplicate rows detected "
        f"({duplicate_percentage:.2f}% of records)."
    )

    # Potential outliers
    key_findings.append(
        f"{total_outliers:,} potential outlier values detected "
        f"across numerical columns."
    )

    # Strong correlations
    strong_correlation_count = sum(
        1 for insight in correlation_insights
        if "(r =" in insight
    )

    key_findings.append(
        f"{strong_correlation_count:,} strong correlations "
        f"detected between numerical variables."
    )

    # Numerical distributions
    distribution_count = sum(
        1 for insight in distribution_insights
        if "(skewness =" in insight
    )

    key_findings.append(
        f"{distribution_count:,} numerical columns analysed "
        f"for distribution patterns."
    )

    # Overall data quality status
    if (
        total_missing == 0
        and duplicate_count == 0
        and total_outliers == 0
    ):
        data_quality_status = "Good"

    elif (
        missing_percentage >= 20
        or duplicate_percentage >= 20
    ):
        data_quality_status = "Poor"

    else:
        data_quality_status = "Needs Review"

    # Status colour
    status_colours = {
        "Good": "#16a34a",
        "Needs Review": "#d97706",
        "Poor": "#dc2626"
    }

    data_quality_colour = status_colours[data_quality_status]

    # Executive Summary
    executive_summary = (
        f"The dataset contains {len(df):,} rows and "
        f"{len(df.columns):,} columns. "
        f"The overall data quality status is {data_quality_status}. "
        f"A total of {total_missing:,} missing values, "
        f"{duplicate_count:,} duplicate records, and "
        f"{total_outliers:,} potential outlier values were detected. "
    )

    if data_quality_status == "Good":
        executive_summary += (
            "No missing values, duplicate records, or potential outliers "
            "were detected. The dataset appears suitable for further analysis."
        )

    elif data_quality_status == "Needs Review":
        executive_summary += (
            "Some data quality issues were identified. Further investigation "
            "and appropriate data cleaning are recommended before analysis."
        )

    else:
        executive_summary += (
            "Significant data quality issues were identified. Data cleaning "
            "and validation are strongly recommended before further analysis."
        )

    # Recommended next steps
    recommendations = []

    # Check completed cleaning operations
    missing_handled = (
        "Missing Value Handling" in cleaning_operations
    )

    duplicates_handled = (
        "Duplicate Removal" in cleaning_operations
    )

    outliers_handled = (
        "Outlier Handling" in cleaning_operations
    )

    # Missing values
    if missing_handled:

        impact = get_cleaning_impact("Missing Value Handling")

        if total_missing > 0:
            recommendations.append(
                f"Missing-value handling has already been performed "
                f"({impact}). The current dataset still contains "
                f"{total_missing:,} missing values. "
                f"Review the remaining missing values if further "
                f"treatment is required."
            )
        else:
            recommendations.append(
                "Missing-value handling has been performed. "
                "No missing values remain in the current dataset."
            )

    elif total_missing > 0:
        recommendations.append(
            "Review missing values and consider an appropriate "
            "treatment method, such as imputation or removal."
        )

    # Duplicate records
    if duplicates_handled:

        impact = get_cleaning_impact("Duplicate Removal")

        if duplicate_count > 0:
            recommendations.append(
                f"Duplicate review has already been performed "
                f"({impact}). The current dataset contains "
                f"{duplicate_count:,} remaining duplicate rows. "
                f"These may have been intentionally retained during "
                f"manual review."
            )
        else:
            recommendations.append(
                "Duplicate review has been completed. "
                "No duplicate rows remain in the current dataset."
            )

    elif duplicate_count > 0:
        recommendations.append(
            "Investigate duplicate records and determine whether "
            "they should be removed to avoid double-counting."
        )

    # Potential outliers
    if outliers_handled:

        impact = get_cleaning_impact("Outlier Handling")

        if total_outliers > 0:
            recommendations.append(
                f"Outlier handling has already been performed "
                f"({impact}). The current dataset still contains "
                f"{total_outliers:,} potential outlier values. "
                f"Review the remaining outliers where necessary."
            )
        else:
            recommendations.append(
                "Outlier handling has been performed. "
                "No potential outliers remain based on the IQR method."
            )

    elif total_outliers > 0:
        recommendations.append(
            "Inspect potential outliers to determine whether they "
            "represent valid observations or data quality issues."
        )

    # Strong correlations
    if strong_correlation_count > 0:
        recommendations.append(
            "Review strongly correlated numerical variables. "
            "Consider potential multicollinearity when preparing "
            "features for machine learning."
        )

    # No recommendations
    if not recommendations:
        recommendations.append(
            "No major data quality issues were detected. "
            "Proceed with exploratory analysis and further modelling."
        )

    # Prepare structured EDA results for Gemini
    # Only aggregated statistics and existing insights are sent.
    analysis_data = {
        "dataset_overview": {
            "rows": len(df),
            "columns": len(df.columns),
            "numerical_columns": len(
                df.select_dtypes(include=["number"]).columns
            ),
            "categorical_columns": len(
                df.select_dtypes(
                    include=["object", "category", "bool", "string"]
                ).columns
            )
        },

        "data_quality": {
            "total_missing_values": total_missing,
            "missing_percentage": round(missing_percentage, 2),
            "duplicate_rows": duplicate_count,
            "duplicate_percentage": round(duplicate_percentage, 2),
            "total_potential_outliers": total_outliers,
            "outlier_details": (
                outlier_results[
                    ["Column Name", "Outlier Count", "Outlier Percentage (%)"]
                ].head(30).to_dict(orient="records")
                if not outlier_results.empty
                else []
            )
        },

        "data_quality_insights": quality_insights[:30],
        "correlation_insights": correlation_insights[:30],
        "numerical_distribution_insights": distribution_insights[:30],
        "categorical_distribution_insights": categorical_insights[:30],
        "key_findings": key_findings[:30],
        "existing_recommendations": recommendations[:30],

        "cleaning_history": [
            {
                "operation": entry.get("Operation"),
                "impact": entry.get("Impact")
            }
            for entry in cleaning_history[-20:]
        ],

        "data_quality_status": data_quality_status
    }

    # Generate AI insights using Gemini
    ai_result = generate_ai_insights(analysis_data)

    # Keep rule-based insights as fallback
    if ai_result:
        # Extract the successful model name and its insights
        ai_model_name = ai_result["model"]
        ai_insights = ai_result["insights"]

        executive_summary = (
            ai_insights.get("executive_summary")
            or executive_summary
        )

        quality_insights = (
            ai_insights.get("data_quality_insights")
            or quality_insights
        )

        correlation_insights = (
            ai_insights.get("correlation_insights")
            or correlation_insights
        )

        distribution_insights = (
            ai_insights.get("numerical_distribution_insights")
            or distribution_insights
        )

        categorical_insights = (
            ai_insights.get("categorical_distribution_insights")
            or categorical_insights
        )

        key_findings = (
            ai_insights.get("key_findings")
            or key_findings
        )

        recommendations = (
            ai_insights.get("recommendations")
            or recommendations
        )

        insight_source = (
            f"Gemini AI-powered insights ({ai_model_name})"
        )

    else:
        insight_source = "Rule-based insights"

    # Convert final insights into HTML
    # These are regenerated because Gemini may have replaced the original lists.
    quality_insights_html = "".join(
        f"<li>{html.escape(str(insight))}</li>"
        for insight in quality_insights
    )

    correlation_insights_html = "".join(
        f"<li>{html.escape(str(insight))}</li>"
        for insight in correlation_insights
    )

    distribution_insights_html = "".join(
        f"<li>{html.escape(str(insight))}</li>"
        for insight in distribution_insights
    )

    categorical_insights_html = "".join(
        f"<li>{html.escape(str(insight))}</li>"
        for insight in categorical_insights
    )

    key_findings_html = "".join(
        f"<li>{html.escape(str(insight))}</li>"
        for insight in key_findings
    )

    recommendations_html = "".join(
        f"<li>{html.escape(str(recommendation))}</li>"
        for recommendation in recommendations
    )

    # Generate HTML sections
    html_content = f"""
    <html>
    <head>
        <meta charset="UTF-8">
        <title>EDA Report</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 40px;
                color: #333;
            }}
            h1, h2 {{
                color: #1f4e79;
            }}
            h2 {{
                margin-top: 35px;
                padding-bottom: 8px;
                border-bottom: 2px solid #1f4e79;
            }}
            table {{
                border-collapse: collapse;
                width: 100%;
                margin-bottom: 30px;
                font-size: 14px;
            }}
            th, td {{
                border: 1px solid #ddd;
                padding: 10px 12px;
                text-align: left;
            }}
            th {{
                background-color: #1f4e79;
                color: white;
                font-weight: bold;
            }}
            tr:nth-child(even) {{
                background-color: #f2f6fc;
            }}
            tr:hover {{
                background-color: #e8eef7;
            }}
            .generated {{
                color: #777;
                font-size: 13px;
            }}
            .report-header {{
                background-color: #f2f6fc;
                padding: 25px;
                border-radius: 8px;
                margin-bottom: 30px;
            }}
            .report-header h1 {{
                margin-bottom: 10px;
            }}
            .report-header h3 {{
                color: #555;
                font-weight: normal;
            }}
            .generated {{
                color: #777;
                font-size: 13px;
            }}
            .toc {{
                background-color: #f8f9fa;
                padding: 20px 40px;
                border-radius: 8px;
                margin-bottom: 30px;
            }}
            .toc li {{
                margin-bottom: 8px;
            }}
            .toc a {{
                color: #1f4e79;
                text-decoration: none;
            }}
            .toc a:hover {{
                text-decoration: underline;
            }}
            .insights-list {{
                padding-left: 25px;
                line-height: 1.8;
                margin-top: 15px;
            }}
            .insights-list li {{
                margin-bottom: 10px;
                color: #334155;
            }}
            .summary-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                gap: 15px;
                margin: 20px 0 30px;
            }}
            .summary-card {{
                background-color: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 18px;
            }}
            .summary-card h4 {{
                margin-top: 0;
                margin-bottom: 12px;
                color: #64748b;
                font-size: 13px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }}
            .summary-value {{
                font-size: 30px;
                font-weight: bold;
                color: #1f4e79;
                margin: 0 0 6px;
            }}
            .summary-description {{
                font-size: 13px;
                color: #64748b;
                margin: 0;
            }}
            #executive-summary {{
                margin-top: 25px;
                padding-top: 15px;
                border-top: 1px solid #dbe3ed;
            }}
            #executive-summary h2 {{
                margin-top: 0;
                border-bottom: none;
                padding-bottom: 0;
            }}
            #executive-summary p {{
                line-height: 1.7;
                color: #334155;
            }}
        </style>
    </head>
    <body>
        <div class="report-header">
            <h1>Exploratory Data Analysis Report</h1>
            <h3>{file_name}</h3>
            <p class="generated">
                Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
            </p>

            <section id="executive-summary">
                <h2>Executive Summary</h2>
                <p>{html.escape(executive_summary)}</p>
            </section>
        </div>

        <h2>Table of Contents</h2>
        <ul class="toc">
            <li><a href="#dataset-overview">1. Dataset Overview</a></li>
            <li><a href="#data-types">2. Data Types</a></li>

            <li>
                <a href="#automatic-insights">3. Automatic Insights</a>
                <ul>
                    <li><a href="#data-quality-insights">3.1 Data Quality Insights</a></li>
                    <li><a href="#correlation-insights">3.2 Correlation Insights</a></li>
                    <li><a href="#numerical-insights">3.3 Numerical Distribution Insights</a></li>
                    <li><a href="#categorical-insights">3.4 Categorical Distribution Insights</a></li>
                </ul>
            </li>

            <li>
                <a href="#data-quality-analysis">4. Data Quality Analysis</a>
                <ul>
                    <li><a href="#missing-analysis">4.1 Missing Value Analysis</a></li>
                    <li><a href="#missing-visualisation">4.2 Missing Value Visualisation</a></li>
                    <li><a href="#outlier-analysis">4.3 Outlier Analysis</a></li>
                    <li><a href="#outlier-visualisation">4.4 Outlier Visualisation</a></li>
                    <li><a href="#duplicate-analysis">4.5 Duplicate Records Analysis</a></li>
                </ul>
            </li>

            <li>
                <a href="#statistical-analysis">5. Statistical Analysis</a>
                <ul>
                    <li><a href="#descriptive-stats">5.1 Descriptive Statistics</a></li>
                    <li><a href="#correlation-analysis">5.2 Correlation Analysis</a></li>
                    <li><a href="#distribution-analysis">5.3 Numerical Distribution Analysis</a></li>
                    <li><a href="#categorical-analysis">5.4 Categorical Distribution Analysis</a></li>
                </ul>
            </li>

            <li><a href="#recommended-next-steps">6. Recommended Next Steps</a></li>  
        </ul>

        <h2 id="dataset-overview">1. Dataset Overview</h2>
        {overview.to_html(index=False, escape=True)}

        <h2 id="data-types">2. Data Types</h2>
        {data_types.to_html(index=False, escape=True)}

        <h2 id="automatic-insights">3. Automatic Insights</h2>

        <h3>Key Findings Summary</h3>
        <p class="generated">
            Insight source: {html.escape(insight_source)}
        </p>

        <h4>Key Findings</h4>
        <ul class="insights-list">
            {key_findings_html}
        </ul>
        <div class="summary-grid">
            <div class="summary-card">
                <h4>Dataset Overview</h4>
                <p class="summary-value">{len(df):,}</p>
                <p class="summary-description">
                    Rows × {len(df.columns):,} columns
                </p>
            </div>

            <div class="summary-card">
                <h4>Missing Values</h4>
                <p class="summary-value">{total_missing:,}</p>
                <p class="summary-description">
                    {missing_percentage:.2f}% of all cells
                </p>
            </div>

            <div class="summary-card">
                <h4>Duplicate Records</h4>
                <p class="summary-value">{duplicate_count:,}</p>
                <p class="summary-description">
                    {duplicate_percentage:.2f}% of records
                </p>
            </div>

            <div class="summary-card">
                <h4>Potential Outliers</h4>
                <p class="summary-value">{total_outliers:,}</p>
                <p class="summary-description">
                    Outlier values detected
                </p>
            </div>

            <div class="summary-card">
                <h4>Strong Correlations</h4>
                <p class="summary-value">{strong_correlation_count:,}</p>
                <p class="summary-description">
                    Strong relationships detected
                </p>
            </div>

            <div class="summary-card">
                <h4>Numerical Distributions</h4>
                <p class="summary-value">{distribution_count:,}</p>
                <p class="summary-description">
                    Numerical columns analysed
                </p>
            </div>

            <div class="summary-card">
                <h4>Overall Data Quality</h4>
                <p class="summary-value" style="color: {data_quality_colour};">{data_quality_status}</p>
                <p class="summary-description">
                    Overall dataset quality assessment
                </p>
            </div>
        </div>

        <h3 id="data-quality-insights">3.1. Data Quality Insights</h3>
        <ul class="insights-list">
            {quality_insights_html}
        </ul>

        <h3 id="correlation-insights">3.2. Correlation Insights</h3>
        <ul class="insights-list">
            {correlation_insights_html}
        </ul>

        <h3 id="numerical-insights">3.3. Numerical Distribution Insights</h3>
        <ul class="insights-list">
            {distribution_insights_html}
        </ul>

        <h3 id="categorical-insights">3.4. Categorical Distribution Insights</h3>
        <ul class="insights-list">
            {categorical_insights_html}
        </ul>

        <h2 id="data-quality-analysis">4. Data Quality Analysis</h2>
        <h3 id="missing-analysis">4.1. Missing Value Analysis</h3>
        {missing_values.to_html(index=False, escape=True)}
        
        <h3 id="missing-visualisation">4.2. Missing Value Visualisation</h3>
        {missing_chart_html}

        <h3 id="outlier-analysis">4.3. Outlier Analysis</h3>
        {outlier_results.to_html(index=False, escape=True)
         if not outlier_results.empty
         else "<p>No numerical columns available for outlier analysis.</p>"}
        
        <h3 id="outlier-visualisation">4.4. Outlier Visualisation</h3>
        {outlier_chart_html}

        <h3 id="duplicate-analysis">4.5. Duplicate Records Analysis</h3>
        {duplicate_summary.to_html(index=False, escape=True)}

        <h2 id="statistical-analysis">5. Statistical Analysis</h2>
        <h3 id="descriptive-stats">5.1. Descriptive Statistics</h3>
        <h4>5.1.1. Numerical Statistics</h4>
        {numerical_stats_html}
        <h4>5.1.2. Categorical Statistics</h4>
        {categorical_stats_html}
        
        <h3 id="correlation-analysis">5.2. Correlation Analysis</h3>
        {correlation_chart_html}

        <h3 id="distribution-analysis">5.3. Numerical Distribution Analysis</h3>
        {histogram_html
         if histogram_html
         else "<p>No numerical columns available for distribution analysis.</p>"}
        
        <h3 id="categorical-analysis">5.4. Categorical Distribution Analysis</h3>
        {categorical_chart_html
         if categorical_chart_html
         else "<p>No categorical columns available for distribution analysis.</p>"}

        <h2 id="recommended-next-steps">6. Recommended Next Steps</h2>
        <ul>
            {recommendations_html}
        </ul>
    </body>
    </html>
    """

    return html_content