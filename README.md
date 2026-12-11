# E-commerce Clickstream Analysis — Big Data Engineering Pipeline

End-to-end Big Data Engineering and Machine Learning project built with **Apache Spark (PySpark 4.3)**, **Spark SQL**, **Spark MLlib**, and an interactive **Streamlit + Plotly** dashboard. The pipeline processes **67.5 million** raw e-commerce clickstream events (**8.39 GB**) using a **Bronze–Silver–Gold Medallion Architecture** to uncover conversion funnel bottlenecks, promotional revenue spikes, session behavior patterns, and real-time purchase intent.

## Team Members

| Name | Student ID | Role |
| :--- | :--- | :--- |
| **Ashraf Khalil Lamie** | `692500619` | Team Leader |
| **Armya Abdelshahed** | `622500006` | Team Member |
| **Ahmed Ayman Ismail** | `692500197` | Team Member |
| **Omar Mohamed Ali** | `622400020` | Team Member |
| **Mark Nasser Seddik** | `692400387` | Team Member |
| **Omar Ahmed Seif** | `692400416` | Team Member |

## Project Structure

```text
ecommerce-clickstream/
├── data/
│   ├── raw/                        # Bronze Layer: 2019-Nov.csv (8.39 GB, ignored by Git)
│   ├── processed/                  # Silver Layer: events_clean.parquet (3.16 GB, ignored by Git)
│   └── dashboard/                  # Gold Layer: 11 aggregated CSV tables (< 100 KB, tracked in Git)
├── notebooks/
│   ├── 01_ingestion_and_cleaning.ipynb
│   ├── 02_eda_and_spark_sql.ipynb
│   └── 03_ml_purchase_prediction.ipynb
├── dashboard/
│   └── app.py                      # Interactive 5-tab Streamlit + Plotly dashboard
├── docs/                           # Project report and presentation materials
├── requirements.txt
├── .gitignore
└── README.md
```

> **Note on GitHub Storage:** Because `data/raw/2019-Nov.csv` (8.39 GB) and `data/processed/events_clean.parquet` (3.16 GB) exceed GitHub's file size limits, they are excluded via `.gitignore`. All 11 lightweight **Gold Layer** tables (`data/dashboard/gold_*.csv`, `< 100 KB` total) are committed to the repository so anyone cloning the repo can run the interactive dashboard immediately.

## Dataset & Attribution

- **Dataset:** eCommerce Behavior Data from Multi Category Store (`2019-Nov.csv`)
- **Provider:** REES46 Marketing Platform via Kaggle
- **Source Link:** [Kaggle — eCommerce Behavior Data from Multi Category Store](https://www.google.com/search?q=https%3A%2F%2Fwww.kaggle.com%2Fdatasets%2Fmkechinov%2Fecommerce-behavior-data-from-multi-category-store)
- **Raw Volume:** 67,501,979 clickstream events (8.39 GB uncompressed CSV) covering November 1–30, 2019 (UTC)
- **Schema (9 Raw Columns):** `event_time`, `event_type` (`view`, `cart`, `purchase`), `product_id`, `category_id`, `category_code`, `brand`, `price`, `user_id`, `user_session`

## Medallion Big Data Architecture

| Layer | Storage Path | Format | Volume | Key Engineering Operations |
| :--- | :--- | :--- | :--- | :--- |
| **Bronze (Raw)** | `data/raw/2019-Nov.csv` | Uncompressed CSV | 67,501,979 rows (8.39 GB) | Explicit `StructType` schema enforcement (zero `inferSchema` double-scan); UTC timestamp parsing; single-pass quality audit (`81.68s`) |
| **Silver (Cleaned)** | `data/processed/events_clean.parquet` | Snappy Parquet (`partitionBy("event_date")`) | 67,213,463 rows (3.16 GB, **-62.4%**) | Removed 288,516 invalid/duplicate rows (188,088 `price <= 0`, 10 null sessions, exact duplicates); filled missing `category_code` (32.44%) & `brand` (13.66%) with `"unknown"`; split `main_category`/`sub_category`; added temporal features; **0 nulls remaining** |
| **Gold (Analytics & ML)** | `data/dashboard/gold_*.csv` | 11 Aggregated CSV Tables | Summary tables (`< 100 KB`) | Spark SQL, `INNER JOIN`, Window Functions (`AVG() OVER`, `DENSE_RANK()`), HyperLogLog++ (`approx_count_distinct`), and Spark MLlib outputs |

### Key Spark 4.3 Engineering Optimizations

- **Explicit Schema Enforcement:** Defined `LongType` for all ID columns (`product_id`, `category_id`, `user_id`) and avoided double-scanning the 8.39 GB CSV.
- **Partitioned Columnar Storage:** Repartitioned by `event_date` across 30 daily Snappy Parquet partitions (`191.36s` write time), reducing disk footprint by **62.4%** and accelerating analytical queries to **4.9s – 9.4s**.
- **Adaptive Query Execution (AQE) & HyperLogLog++:** Enabled `spark.sql.adaptive.enabled` with partition coalescing and used `approx_count_distinct(..., rsd=0.01)` to prevent JVM out-of-memory errors on high-cardinality UUID session counts.
- **Windows Spark 4.3 Parquet Stability:** Disabled `spark.hadoop.parquet.hadoop.vectored.io.enabled` to prevent Windows IOCP kernel pool exhaustion during concurrent Parquet reads.
- **Zero-Leakage MLlib Pipelines:** Engineered session features strictly from pre-purchase (`view` and `cart`) events and applied inverse-frequency class weights (`weightCol`) to address the 5.6% positive class imbalance.

## Verified Analytical & ML Results

### Executive E-commerce KPIs (November 2019)

| Metric | Verified Value |
| :--- | :--- |
| Clean Clickstream Events | 67,213,463 (`63.37M` views, `2.93M` carts, `916,930` purchases) |
| Approximate Unique Users / Sessions | ~3,759,890 users / ~13,695,173 sessions (13,760,092 exact sessions) |
| Total Revenue | \$275,193,080.81 (\$275.19M) |
| Average Purchased Item Price | \$300.12 |
| View-to-Cart / Cart-to-Purchase Rate | 4.62% / 31.34% |
| Overall Conversion / Cart Abandonment | 1.45% / 68.66% |
| Peak Revenue Day | 2019-11-17 (\$57.77M, 3.22% conversion), followed by 2019-11-16 (\$23.44M) and Black Friday 2019-11-29 (\$9.64M) |
| Highest-Converting Session Window | 1–15 minutes (10.14% – 10.98% conversion vs. 0.07% for single-event 0s bounces) |

### Spark MLlib Session Purchase Prediction (80/20 Test Split)

| Model | ROC-AUC | PR-AUC | Accuracy | Precision | Recall | F1-Score | Train Time |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Gradient-Boosted Trees (GBT)** | **0.9304** | **0.4968** | 0.8976 | 0.3369 | **0.8687** | 0.4855 | 215.11s |
| **Random Forest** | 0.9237 | 0.4670 | **0.9118** | **0.3713** | 0.8436 | **0.5157** | 56.23s |
| **Logistic Regression** | 0.8992 | 0.3837 | 0.9118 | 0.3711 | 0.8436 | 0.5155 | **49.98s** |

- **Top Predictive Features (GBT):** `has_cart` (75.52%), `pre_purchase_duration_sec` (6.53%), `session_start_hour` (4.23%), `price_spread` (3.87%), `cart_to_view_ratio` (1.69%).
- **GBT Confusion Matrix (Test Set):** `TN = 234,171`, `FP = 26,232`, `FN = 2,014`, `TP = 13,328` (captures 86.87% of true buyers while flagging high-intent cart abandoners for retention campaigns).

## Prerequisites & Environment Setup

### 1. System Requirements

- **Python:** 3.12+ (tested on Python 3.12.3)
- **Java:** OpenJDK 17 (64-bit, e.g., Eclipse Temurin 17)
- **RAM:** 8 GB minimum (16 GB recommended; Spark driver configured to `4g`)
- **Disk Space:** ~15 GB free (8.4 GB raw CSV + 3.2 GB Silver Parquet + temp shuffle space)

### 2. Windows Hadoop Setup (`winutils.exe` & `hadoop.dll`)

On Windows, PySpark requires Hadoop 3.3.6 native binaries to write Parquet files. Run the following PowerShell commands once, then restart VS Code / terminal:

```powershell
New-Item -ItemType Directory -Force -Path "C:\hadoop\bin"
Invoke-WebRequest -Uri "https://github.com/cdarlint/winutils/raw/refs/heads/master/hadoop-3.3.6/bin/winutils.exe" -OutFile "C:\hadoop\bin\winutils.exe"
Invoke-WebRequest -Uri "https://github.com/cdarlint/winutils/raw/refs/heads/master/hadoop-3.3.6/bin/hadoop.dll" -OutFile "C:\hadoop\bin\hadoop.dll"
[Environment]::SetEnvironmentVariable("HADOOP_HOME", "C:\hadoop", "User")
$oldPath = [Environment]::GetEnvironmentVariable("Path", "User")
if ($oldPath -notlike "*C:\hadoop\bin*") { [Environment]::SetEnvironmentVariable("Path", "$oldPath;C:\hadoop\bin", "User") }
```

### 3. Python Virtual Environment & Dependencies

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

*(If PowerShell blocks script activation, run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` first.)*

### 4. Download the Raw Dataset (Required Only to Re-Run Spark Notebooks)

Download `2019-Nov.csv` from Kaggle and place it at:

```text
data/raw/2019-Nov.csv
```

## How to Run the Pipeline

### Option A: Launch the Interactive Dashboard Immediately (Using Committed Gold Data)

```powershell
streamlit run dashboard/app.py
```

### Option B: Re-Run the Full Bronze $\rightarrow$ Silver $\rightarrow$ Gold PySpark Pipeline

Execute the three Jupyter Notebooks in order using the `venv` kernel:

1. **Bronze $\rightarrow$ Silver Ingestion & Cleaning:** Run `notebooks/01_ingestion_and_cleaning.ipynb` to audit the 8.39 GB CSV and write `data/processed/events_clean.parquet`.
2. **EDA, Spark SQL & Gold Layer Export:** Run `notebooks/02_eda_and_spark_sql.ipynb` to generate 8 analytical Gold CSVs in `data/dashboard/`.
3. **Spark MLlib Purchase Prediction:** Run `notebooks/03_ml_purchase_prediction.ipynb` to train and evaluate all 3 classifiers and export 3 ML Gold CSVs in `data/dashboard/`.
4. **Launch Dashboard:** Run `streamlit run dashboard/app.py` and open `http://localhost:8501`.