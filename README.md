# 🔍 Data Detective – Interactive Data Analysis Tool

An interactive data analysis application built with **Python and Streamlit** to help users explore datasets, identify data quality issues, perform data cleaning, and generate exploratory data analysis (EDA) reports.

## 📌 Project Overview

Data Detective is designed to simplify the initial stages of data analysis by providing an accessible interface for understanding datasets without requiring users to write extensive code.

Users can upload CSV or Excel files, explore dataset characteristics, identify potential data quality issues, and generate an HTML EDA report containing statistical summaries, visualisations, automatic insights, and recommended next steps.

## 📊 Project Objectives

This project was developed to:
- Build an interactive data analysis application using Python.
- Automate common exploratory data analysis tasks.
- Improve accessibility to data profiling and data quality assessment.
- Provide meaningful insights through statistical analysis and visualisation.
- Generate structured EDA reports to support data-driven decision-making.

## ✨ Key Features

### 1. Dashboard
- Provides an overview of the uploaded dataset.
- Displays key dataset information and data quality indicators.
- Offers a central starting point for exploring the application.

### 2. Data Overview
- Displays dataset dimensions (rows and columns).
- Examines column names and data types.
- Presents descriptive statistics for numerical and categorical variables.
- Provides an initial understanding of the dataset's structure.

### 3. Data Quality
- Identifies missing values and their distribution.
- Detects duplicate records.
- Identifies potential outliers using the Interquartile Range (IQR) method.
- Highlights potential data quality issues for further investigation.

### 4. Visual Analytics
- Generates interactive histograms to explore numerical distributions.
- Creates bar charts for categorical variables.
- Displays correlation heatmaps to examine relationships between numerical variables.
- Uses boxplots to visualise potential outliers.

### 5. Data Cleaning
- Provides functionality to clean uploaded datasets.
- Supports data cleaning workflows for addressing data quality issues.
- Maintains a downloadable cleaning history to track changes made during the cleaning process.

### 6. EDA Report
- Generates an exploratory data analysis report in HTML format.
- Includes an executive summary and dataset overview.
- Presents data quality summary cards.
- Provides automatically generated insights into missing values, duplicates, outliers, numerical distributions, categorical patterns, and correlations.
- Uses Google Gemini AI to interpret analysis results and generate contextual insights and actionable recommendations.
- Supports multiple Gemini models with automatic fallback when a model is temporarily unavailable.
- Displays the name of the Gemini model used to generate the insights.
- Retains rule-based insights as a fallback when AI-generated insights are unavailable.
- Includes recommended next steps based on the analysis findings.

## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Web Application | Streamlit |
| Data Manipulation | Pandas, NumPy |
| Data Visualisation | Plotly |
| Statistical Analysis | SciPy |
| Excel File Support | OpenPyXL |
| Development Environment | Jupyter Notebook, IPython Kernel |
| AI Integration | Google Gemini API, google-genai |

## 📂 Project Structure

```text
Data-Detective/
│
├── modules/
│   ├── ai_insights.py
│   ├── data_cleaning.py
│   ├── data_loader.py
│   ├── data_profiler.py
│   ├── duplicate_analysis.py
│   ├── eda_report.py
│   ├── missing_values.py
│   ├── outlier_detection.py
│   └── visualisation.py
│
├── sample_data/
│   └── test_dataset.csv
│
├── app.py
│
├── README.md
│
└── requirements.txt
```

## 🚀 Getting Started

### Prerequisites

- Python 3.12 or compatible Python version
- pip
- Git

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

Navigate to the project directory:

```bash
cd Data-Detective
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment.

**macOS / Linux:**

```bash
source .venv/bin/activate
```

**Windows:**

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Gemini API

Data Detective uses the Google Gemini API to generate AI-powered EDA insights.

1. Obtain an API key from [Google AI Studio](https://aistudio.google.com/apikey).
2. Create a `.streamlit` folder in the project directory.
3. Inside the folder, create a `secrets.toml` file.
4. Add your API key:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Keep your API key private and do not commit `secrets.toml` to GitHub.

If Gemini is unavailable, Data Detective can fall back to rule-based insights.

### 5. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser. If it does not open automatically, navigate to:

```text
http://localhost:8501
```

## 🌐 Live Demo

Explore the application here:

**[Data Detective – Interactive Data Analysis Tool](https://data-detective-dn9hxeem2i2ayb5yintw44.streamlit.app/)**

## Future Enhancements

Potential areas for future development include:
- Automated recommendations for data cleaning.
- More advanced statistical analysis and visualisations.

## 👩‍💻 Author

**Jia Yee | Exploring Data & Beyond**

An aspiring Data Scientist and Data Analyst interested in data analytics, machine learning, and building practical data-driven applications.

- [LinkedIn](https://linkedin.com/in/jia-yee-lee-76051824a/)
- [GitHub](https://github.com/jylee0912)
- [Tableau](https://public.tableau.com/app/profile/jia.yee.lee/vizzes)

---

**Data Detective – Making data exploration more accessible and interactive.**