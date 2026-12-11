from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="E-commerce Clickstream Analysis | Big Data Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }
    div[data-testid="stMetric"] {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 14px 16px;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.85rem;
        color: #475569;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.55rem;
        color: #0f172a;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def resolve_gold_dir() -> Path:
    script_dir = Path(__file__).resolve().parent
    candidate_parent = script_dir.parent / "data" / "dashboard"
    if candidate_parent.exists():
        return candidate_parent
    candidate_cwd = Path.cwd() / "data" / "dashboard"
    if candidate_cwd.exists():
        return candidate_cwd
    raise FileNotFoundError(
        "Could not locate data/dashboard/. Run Notebooks 02 and 03 first to generate the Gold Layer CSV files."
    )


@st.cache_data
def load_gold_tables(gold_dir_str: str) -> dict:
    gold_dir = Path(gold_dir_str)
    tables = {
        "kpis": pd.read_csv(gold_dir / "gold_kpis.csv"),
        "daily": pd.read_csv(gold_dir / "gold_daily_metrics.csv", parse_dates=["event_date"]),
        "hourly": pd.read_csv(gold_dir / "gold_hourly_traffic.csv"),
        "category": pd.read_csv(gold_dir / "gold_category_funnel.csv"),
        "brands": pd.read_csv(gold_dir / "gold_top_brands_by_category.csv"),
        "daily_cat": pd.read_csv(gold_dir / "gold_daily_category.csv", parse_dates=["event_date"]),
        "session_behavior": pd.read_csv(gold_dir / "gold_session_behavior.csv"),
        "session_buckets": pd.read_csv(gold_dir / "gold_session_buckets.csv"),
        "ml_models": pd.read_csv(gold_dir / "gold_ml_model_comparison.csv"),
        "ml_fi": pd.read_csv(gold_dir / "gold_ml_feature_importance.csv"),
        "ml_cm": pd.read_csv(gold_dir / "gold_ml_confusion_matrix.csv"),
    }
    return tables


GOLD_DIR = resolve_gold_dir()
data = load_gold_tables(str(GOLD_DIR))

kpis_df = data["kpis"]
daily_df = data["daily"].sort_values("event_date")
hourly_df = data["hourly"]
category_df = data["category"]
brands_df = data["brands"]
daily_cat_df = data["daily_cat"]
session_behavior_df = data["session_behavior"]
session_buckets_df = data["session_buckets"].sort_values("bucket_order")
ml_models_df = data["ml_models"].sort_values("roc_auc", ascending=False).reset_index(drop=True)
ml_fi_df = data["ml_fi"].sort_values("importance", ascending=True)

st.title("E-commerce Clickstream Analysis")
st.caption(
    "Interactive Big Data Analytics Dashboard powered by Apache Spark (PySpark 4.3), Spark SQL, Spark MLlib, and a Bronze-Silver-Gold Medallion Pipeline over 67.5M November 2019 e-commerce events (REES46 Multi-Category Store)."
)

st.sidebar.header("Interactive Filters")

min_date = daily_cat_df["event_date"].min().date()
max_date = daily_cat_df["event_date"].max().date()
date_selection = st.sidebar.date_input(
    "Date Range (November 2019)",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if isinstance(date_selection, tuple) and len(date_selection) == 2:
    start_date, end_date = date_selection
else:
    start_date = end_date = date_selection

exclude_unknown = st.sidebar.checkbox("Exclude 'unknown' category", value=False)

available_categories = sorted(daily_cat_df["main_category"].unique().tolist())
if exclude_unknown and "unknown" in available_categories:
    available_categories = [c for c in available_categories if c != "unknown"]

selected_categories = st.sidebar.multiselect(
    "Main Categories",
    options=available_categories,
    default=available_categories,
)

brand_categories = sorted(brands_df["main_category"].unique().tolist())
default_brand_cat_idx = brand_categories.index("electronics") if "electronics" in brand_categories else 0
selected_brand_category = st.sidebar.selectbox(
    "Category for Brand Market Share",
    options=brand_categories,
    index=default_brand_cat_idx,
)

selected_ml_model = st.sidebar.selectbox(
    "Spark MLlib Model Inspection",
    options=ml_models_df["model"].tolist(),
    index=0,
)

st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Dataset Scope (Full Month)**\n"
    f"- Clean Events: `{int(kpis_df['total_events'].iloc[0]):,}`\n"
    f"- Unique Users (~1% HLL): `{int(kpis_df['approx_unique_users'].iloc[0]):,}`\n"
    f"- Unique Sessions (~1%): `{int(kpis_df['approx_unique_sessions'].iloc[0]):,}`\n"
    f"- Unique Products (~1%): `{int(kpis_df['approx_unique_products'].iloc[0]):,}`"
)

if not selected_categories:
    st.warning("Please select at least one category in the sidebar to display analytics.")
    st.stop()

filtered_dc = daily_cat_df[
    (daily_cat_df["event_date"].dt.date >= start_date)
    & (daily_cat_df["event_date"].dt.date <= end_date)
    & (daily_cat_df["main_category"].isin(selected_categories))
].copy()

filtered_daily = (
    filtered_dc.groupby("event_date", as_index=False)[["views", "carts", "purchases", "revenue"]]
    .sum()
    .sort_values("event_date")
)
filtered_daily["conversion_pct"] = (
    filtered_daily["purchases"] * 100.0 / filtered_daily["views"].replace(0, pd.NA)
).fillna(0.0).round(2)
filtered_daily["rolling_7d_revenue"] = (
    filtered_daily["revenue"].rolling(window=7, min_periods=1).mean().round(2)
)

tot_views = int(filtered_dc["views"].sum())
tot_carts = int(filtered_dc["carts"].sum())
tot_purchases = int(filtered_dc["purchases"].sum())
tot_revenue = float(filtered_dc["revenue"].sum())
view_to_cart = (tot_carts * 100.0 / tot_views) if tot_views else 0.0
cart_to_purchase = (tot_purchases * 100.0 / tot_carts) if tot_carts else 0.0
overall_conv = (tot_purchases * 100.0 / tot_views) if tot_views else 0.0
cart_abandon = ((tot_carts - tot_purchases) * 100.0 / tot_carts) if tot_carts else 0.0
avg_item_rev = (tot_revenue / tot_purchases) if tot_purchases else 0.0

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Executive Overview",
    "Categories & Brands",
    "Time & Sessions",
    "Spark MLlib Model",
    "Big Data Architecture",
])

with tab1:
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Revenue", f"${tot_revenue / 1e6:,.2f}M")
    c2.metric("Total Purchases", f"{tot_purchases:,}")
    c3.metric("Overall Conversion", f"{overall_conv:.2f}%")
    c4.metric("Cart Abandonment", f"{cart_abandon:.2f}%")
    c5.metric("Avg Item Price", f"${avg_item_rev:,.2f}")

    st.markdown("")
    left_col, right_col = st.columns([1.0, 1.6])

    with left_col:
        st.subheader("Clickstream Conversion Funnel")
        funnel_fig = go.Figure(
            go.Funnel(
                y=["Product Views", "Add to Cart", "Purchases"],
                x=[tot_views, tot_carts, tot_purchases],
                textinfo="value+percent initial+percent previous",
                marker={"color": ["#1d4ed8", "#2563eb", "#0f766e"]},
            )
        )
        funnel_fig.update_layout(
            margin=dict(l=10, r=10, t=20, b=10),
            height=380,
        )
        st.plotly_chart(funnel_fig, use_container_width=True)

    with right_col:
        st.subheader("Daily Revenue & 7-Day Rolling Average")
        rev_fig = go.Figure()
        rev_fig.add_trace(
            go.Bar(
                x=filtered_daily["event_date"],
                y=filtered_daily["revenue"],
                name="Daily Revenue ($)",
                marker_color="#93c5fd",
            )
        )
        rev_fig.add_trace(
            go.Scatter(
                x=filtered_daily["event_date"],
                y=filtered_daily["rolling_7d_revenue"],
                name="7-Day Rolling Avg ($)",
                mode="lines+markers",
                line=dict(color="#1e3a8a", width=3),
            )
        )
        rev_fig.update_layout(
            xaxis_title="Date (UTC)",
            yaxis_title="Revenue (USD)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(l=10, r=10, t=30, b=10),
            height=380,
        )
        st.plotly_chart(rev_fig, use_container_width=True)

    st.subheader("Daily Conversion Rate Trend (%)")
    conv_fig = px.line(
        filtered_daily,
        x="event_date",
        y="conversion_pct",
        markers=True,
        labels={"event_date": "Date (UTC)", "conversion_pct": "View-to-Purchase Conversion (%)"},
    )
    conv_fig.update_traces(line=dict(color="#0f766e", width=2.5))
    conv_fig.update_layout(margin=dict(l=10, r=10, t=15, b=10), height=280)
    st.plotly_chart(conv_fig, use_container_width=True)

    peak_day_row = filtered_daily.loc[filtered_daily["revenue"].idxmax()]
    st.info(
        f"**Key Finding (Filtered Scope):** View-to-Cart rate is **{view_to_cart:.2f}%** and Cart-to-Purchase rate is **{cart_to_purchase:.2f}%**, leaving **{cart_abandon:.2f}%** cart abandonment. "
        f"Peak revenue occurred on **{peak_day_row['event_date'].strftime('%Y-%m-%d')}** with **${peak_day_row['revenue']:,.2f}** and **{peak_day_row['conversion_pct']:.2f}%** conversion."
    )

with tab2:
    cat_filtered = (
        filtered_dc.groupby("main_category", as_index=False)[["views", "carts", "purchases", "revenue"]]
        .sum()
        .sort_values("revenue", ascending=False)
    )
    cat_filtered["conversion_pct"] = (
        cat_filtered["purchases"] * 100.0 / cat_filtered["views"].replace(0, pd.NA)
    ).fillna(0.0).round(2)
    cat_filtered["cart_abandonment_pct"] = (
        (cat_filtered["carts"] - cat_filtered["purchases"]) * 100.0 / cat_filtered["carts"].replace(0, pd.NA)
    ).fillna(0.0).round(2)

    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Revenue by Main Category")
        cat_rev_fig = px.bar(
            cat_filtered.head(12).sort_values("revenue", ascending=True),
            x="revenue",
            y="main_category",
            orientation="h",
            color="conversion_pct",
            color_continuous_scale="Teal",
            labels={"revenue": "Revenue (USD)", "main_category": "Category", "conversion_pct": "Conv %"},
        )
        cat_rev_fig.update_layout(margin=dict(l=10, r=10, t=20, b=10), height=420)
        st.plotly_chart(cat_rev_fig, use_container_width=True)

    with col_b:
        st.subheader(f"Top Brands in '{selected_brand_category}' (Spark SQL JOIN + DENSE_RANK)")
        brand_sub = brands_df[brands_df["main_category"] == selected_brand_category].sort_values(
            "brand_revenue", ascending=True
        )
        brand_fig = px.bar(
            brand_sub,
            x="brand_revenue",
            y="brand",
            orientation="h",
            text="category_revenue_share_pct",
            color="brand_conversion_pct",
            color_continuous_scale="Blues",
            labels={
                "brand_revenue": "Brand Revenue (USD)",
                "brand": "Brand",
                "brand_conversion_pct": "Conv %",
            },
        )
        brand_fig.update_traces(texttemplate="%{text:.1f}% share", textposition="outside")
        brand_fig.update_layout(margin=dict(l=10, r=40, t=20, b=10), height=420)
        st.plotly_chart(brand_fig, use_container_width=True)

    st.subheader("Category Funnel Breakdown")
    st.dataframe(
        cat_filtered.style.format({
            "views": "{:,}",
            "carts": "{:,}",
            "purchases": "{:,}",
            "revenue": "${:,.2f}",
            "conversion_pct": "{:.2f}%",
            "cart_abandonment_pct": "{:.2f}%",
        }),
        use_container_width=True,
        hide_index=True,
    )

with tab3:
    st.subheader("Hourly vs. Day-of-Week Activity Heatmap (UTC)")
    heat_metric = st.radio(
        "Select Heatmap Metric",
        options=["revenue", "total_events", "purchases", "conversion_pct"],
        format_func=lambda m: {
            "revenue": "Revenue (USD)",
            "total_events": "Total Events",
            "purchases": "Purchases",
            "conversion_pct": "Conversion Rate (%)",
        }[m],
        horizontal=True,
    )

    day_order = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    heat_pivot = (
        hourly_df.pivot(index="day_name", columns="event_hour", values=heat_metric)
        .reindex(day_order)
    )
    heat_fig = px.imshow(
        heat_pivot,
        aspect="auto",
        color_continuous_scale="YlGnBu",
        labels=dict(x="Hour of Day (UTC)", y="Day of Week", color=heat_metric),
    )
    heat_fig.update_layout(margin=dict(l=10, r=10, t=15, b=10), height=360)
    st.plotly_chart(heat_fig, use_container_width=True)

    s_left, s_right = st.columns([1.4, 1.0])

    with s_left:
        st.subheader("Session Duration vs. Conversion Rate")
        sess_fig = go.Figure()
        sess_fig.add_trace(
            go.Bar(
                x=session_buckets_df["duration_bucket"],
                y=session_buckets_df["session_count"],
                name="Total Sessions",
                marker_color="#cbd5e1",
                yaxis="y1",
            )
        )
        sess_fig.add_trace(
            go.Scatter(
                x=session_buckets_df["duration_bucket"],
                y=session_buckets_df["conversion_rate_pct"],
                name="Conversion Rate (%)",
                mode="lines+markers",
                line=dict(color="#0f766e", width=3),
                marker=dict(size=8),
                yaxis="y2",
            )
        )
        sess_fig.update_layout(
            xaxis_title="Session Duration Bucket",
            yaxis=dict(title="Number of Sessions", side="left"),
            yaxis2=dict(title="Conversion Rate (%)", overlaying="y", side="right"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(l=10, r=10, t=30, b=10),
            height=360,
        )
        st.plotly_chart(sess_fig, use_container_width=True)

    with s_right:
        st.subheader("Converted vs. Non-Converted Sessions")
        sb_display = session_behavior_df.copy()
        sb_display["converted"] = sb_display["converted"].map({0: "Non-Converted", 1: "Converted"})
        st.dataframe(
            sb_display.style.format({
                "session_count": "{:,}",
                "avg_events": "{:.2f}",
                "avg_views": "{:.2f}",
                "avg_carts": "{:.2f}",
                "avg_duration_sec": "{:,.1f}s",
                "avg_revenue": "${:,.2f}",
            }),
            use_container_width=True,
            hide_index=True,
        )
        st.info(
            "Sessions lasting **1–15 minutes** achieve the highest conversion rates (**10.14% – 10.98%**), compared to just **0.07%** for single-event (0s) bounce sessions."
        )

with tab4:
    st.subheader("Spark MLlib Session Purchase Prediction (Leakage-Free Pre-Purchase Features)")
    st.caption(
        "Trained on a 10% stratified sample (~1.37M sessions, 80/20 split) with inverse-frequency class weights (`weightCol`) to address the 5.6% positive class rate."
    )

    m_row = ml_models_df[ml_models_df["model"] == selected_ml_model].iloc[0]
    mc1, mc2, mc3, mc4, mc5 = st.columns(5)
    mc1.metric("ROC-AUC", f"{m_row['roc_auc']:.4f}")
    mc2.metric("PR-AUC", f"{m_row['pr_auc']:.4f}")
    mc3.metric("Recall", f"{m_row['recall'] * 100:.2f}%")
    mc4.metric("Precision", f"{m_row['precision'] * 100:.2f}%")
    mc5.metric("F1-Score", f"{m_row['f1_score']:.4f}")

    ml_left, ml_right = st.columns(2)

    with ml_left:
        st.subheader("Model Comparison Across Metrics")
        melted_ml = ml_models_df.melt(
            id_vars="model",
            value_vars=["roc_auc", "pr_auc", "recall", "precision", "f1_score"],
            var_name="Metric",
            value_name="Score",
        )
        comp_fig = px.bar(
            melted_ml,
            x="Metric",
            y="Score",
            color="model",
            barmode="group",
            text_auto=".3f",
            color_discrete_sequence=["#1e3a8a", "#0f766e", "#64748b"],
        )
        comp_fig.update_layout(
            yaxis_range=[0, 1.05],
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(l=10, r=10, t=30, b=10),
            height=380,
        )
        st.plotly_chart(comp_fig, use_container_width=True)

    with ml_right:
        st.subheader(f"Confusion Matrix — {selected_ml_model}")
        cm_matrix = [
            [int(m_row["tn"]), int(m_row["fp"])],
            [int(m_row["fn"]), int(m_row["tp"])],
        ]
        cm_fig = px.imshow(
            cm_matrix,
            x=["Predicted: No Buy (0)", "Predicted: Buy (1)"],
            y=["Actual: No Buy (0)", "Actual: Buy (1)"],
            text_auto=",",
            color_continuous_scale="Blues",
        )
        cm_fig.update_layout(margin=dict(l=10, r=10, t=20, b=10), height=380)
        st.plotly_chart(cm_fig, use_container_width=True)

    fi_left, fi_right = st.columns([1.3, 1.0])

    with fi_left:
        st.subheader(f"Top Feature Importances ({ml_fi_df['model'].iloc[0]})")
        fi_fig = px.bar(
            ml_fi_df.tail(10),
            x="importance",
            y="feature",
            orientation="h",
            text_auto=".3f",
            color="importance",
            color_continuous_scale="Teal",
            labels={"importance": "Importance Score", "feature": "Feature"},
        )
        fi_fig.update_layout(margin=dict(l=10, r=20, t=20, b=10), height=360, showlegend=False)
        st.plotly_chart(fi_fig, use_container_width=True)

    with fi_right:
        st.subheader("All Models Benchmark Table")
        st.dataframe(
            ml_models_df[["model", "roc_auc", "pr_auc", "accuracy", "precision", "recall", "f1_score", "train_time_sec"]].style.format({
                "roc_auc": "{:.4f}",
                "pr_auc": "{:.4f}",
                "accuracy": "{:.4f}",
                "precision": "{:.4f}",
                "recall": "{:.4f}",
                "f1_score": "{:.4f}",
                "train_time_sec": "{:.1f}s",
            }),
            use_container_width=True,
            hide_index=True,
        )
        st.info(
            "**Engineering Takeaway:** GBT achieves the highest **ROC-AUC (0.9304)** and **PR-AUC (0.4968, ~9x random baseline)** while capturing **86.87%** of buyers. Random Forest delivers nearly identical ranking power (**0.9237**) with the highest **F1 (0.5157)** at **3.8x faster** training speed."
        )

with tab5:
    st.subheader("Medallion Big Data Pipeline & Engineering Benchmarks")
    arch_df = pd.DataFrame([
        {
            "Layer": "Bronze (Raw)",
            "Storage Path": "data/raw/2019-Nov.csv",
            "Format": "CSV (Uncompressed)",
            "Rows": "67,501,979",
            "Size": "8.39 GB",
            "Key Engineering Action": "Explicit StructType schema; UTC parsing; single-pass quality audit (81.68s)",
        },
        {
            "Layer": "Silver (Cleaned)",
            "Storage Path": "data/processed/events_clean.parquet",
            "Format": "Snappy Parquet (30 daily partitions)",
            "Rows": "67,213,463 (99.57%)",
            "Size": "3.16 GB (-62.4%)",
            "Key Engineering Action": "Removed 288,516 invalid/duplicate rows; 0 nulls left; category & time features",
        },
        {
            "Layer": "Gold (Analytics & ML)",
            "Storage Path": "data/dashboard/gold_*.csv",
            "Format": "11 Aggregated CSV Tables",
            "Rows": "Summary Tables",
            "Size": "< 100 KB",
            "Key Engineering Action": "Spark SQL, Joins, Window Functions (AVG, DENSE_RANK), HLL++, Spark MLlib",
        },
    ])
    st.dataframe(arch_df, use_container_width=True, hide_index=True)

    st.markdown(
        """
        **Key Spark 4.3 Engineering Optimizations Applied:**
        - **Schema Enforcement:** Defined `StructType` explicitly to avoid scanning 8.4 GB twice with `inferSchema=True`.
        - **Partitioned Columnar Storage:** Repartitioned by `event_date` (30 daily Snappy Parquet partitions), shrinking storage by **62.4%** and enabling sub-10s analytical queries.
        - **Adaptive Query Execution (AQE) & HyperLogLog++:** Enabled Spark AQE partition coalescing and used `approx_count_distinct` to prevent JVM OOM on high-cardinality UUID session counts.
        - **Zero-Leakage MLlib Pipelines:** Built pre-purchase session features strictly from `view`/`cart` events and applied inverse-frequency `weightCol` across Logistic Regression, Random Forest, and GBT.
        """
    )