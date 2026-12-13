from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Clickstream Analytics | Big Data Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY = "#0F2942"
NAVY_SOFT = "#2B4C6F"
TEAL = "#0F766E"
SLATE_DARK = "#334155"
SLATE_MID = "#64748B"
SLATE_LIGHT = "#94A3B8"
SLATE_PALE = "#CBD5E1"
BG_MAIN = "#F5F7FA"
BG_CARD = "#FFFFFF"
BORDER = "#E2E8F0"
GRID_COLOR = "#EDF2F7"

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        background-color: {BG_MAIN} !important;
        color: {NAVY} !important;
    }}

    header[data-testid="stHeader"] {{
        background-color: rgba(245, 247, 250, 0.94) !important;
        border-bottom: 1px solid {BORDER};
    }}

    header[data-testid="stHeader"] * {{
        color: {NAVY} !important;
    }}

    .block-container {{
        padding-top: 3.4rem !important;
        padding-bottom: 2.2rem !important;
        max-width: 1520px;
    }}

    section[data-testid="stSidebar"] {{
        background-color: {BG_CARD} !important;
        border-right: 1px solid {BORDER};
    }}

    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span {{
        color: {SLATE_DARK} !important;
    }}

    section[data-testid="stSidebar"] [data-baseweb="input"],
    section[data-testid="stSidebar"] [data-baseweb="base-input"],
    section[data-testid="stSidebar"] [data-baseweb="select"] > div {{
        background-color: {BG_MAIN} !important;
        border: 1px solid {SLATE_PALE} !important;
        border-radius: 10px !important;
        color: {NAVY} !important;
    }}

    section[data-testid="stSidebar"] input {{
        background-color: {BG_MAIN} !important;
        color: {NAVY} !important;
        -webkit-text-fill-color: {NAVY} !important;
    }}

    section[data-testid="stSidebar"] [data-baseweb="tag"] {{
        background-color: #E8EEF5 !important;
        border: 1px solid {SLATE_PALE} !important;
        border-radius: 6px !important;
    }}

    section[data-testid="stSidebar"] [data-baseweb="tag"] span {{
        color: {NAVY} !important;
        font-weight: 500 !important;
    }}

    section[data-testid="stSidebar"] [data-baseweb="tag"] svg {{
        fill: {SLATE_MID} !important;
    }}

    .cmd-header {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 12px;
        background-color: {NAVY};
        border-radius: 14px;
        padding: 18px 24px;
        margin-bottom: 16px;
        box-shadow: 0 6px 20px rgba(15, 41, 66, 0.12);
    }}

    .cmd-title {{
        font-size: 1.55rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #FFFFFF;
        margin: 0;
    }}

    .cmd-sub {{
        font-size: 0.84rem;
        color: #CBD5E1;
        margin: 4px 0 0 0;
    }}

    .cmd-badges {{
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
    }}

    .cmd-pill {{
        background: rgba(255, 255, 255, 0.10);
        border: 1px solid rgba(255, 255, 255, 0.22);
        color: #F1F5F9;
        border-radius: 999px;
        padding: 6px 14px;
        font-size: 0.78rem;
        font-weight: 600;
    }}

    .hero-banner {{
        background-color: {NAVY};
        border-left: 5px solid {TEAL};
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 12px;
        box-shadow: 0 6px 18px rgba(15, 41, 66, 0.10);
        color: #FFFFFF;
    }}

    .hero-banner-label {{
        font-size: 0.74rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #CBD5E1;
        margin-bottom: 4px;
    }}

    .hero-banner-val {{
        font-size: 2.15rem;
        font-weight: 800;
        line-height: 1.08;
        color: #FFFFFF;
        letter-spacing: -0.03em;
    }}

    .hero-banner-sub {{
        font-size: 0.82rem;
        font-weight: 500;
        color: #CBD5E1;
        margin-top: 6px;
    }}

    .glass-card {{
        background-color: {BG_CARD};
        border: 1px solid {BORDER};
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 2px 10px rgba(15, 41, 66, 0.04);
        margin-bottom: 12px;
    }}

    .card-kicker {{
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: {SLATE_MID};
        margin-bottom: 4px;
    }}

    .card-val {{
        font-size: 1.42rem;
        font-weight: 800;
        color: {NAVY};
        line-height: 1.2;
    }}

    .card-val-teal {{
        color: {TEAL};
    }}

    .card-delta {{
        font-size: 0.76rem;
        color: {SLATE_MID};
        margin-top: 3px;
    }}

    .section-title {{
        font-size: 0.96rem;
        font-weight: 700;
        color: {NAVY};
        margin: 2px 0 8px 2px;
    }}

    .insight-box {{
        background-color: {BG_CARD};
        border: 1px solid {BORDER};
        border-left: 4px solid {TEAL};
        border-radius: 10px;
        padding: 13px 16px;
        font-size: 0.88rem;
        color: {SLATE_DARK};
        line-height: 1.55;
        margin-top: 8px;
    }}

    .stTabs [data-baseweb="tab-list"] {{
        gap: 6px;
        background-color: {BG_CARD};
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 6px;
        margin-bottom: 16px;
    }}

    .stTabs [data-baseweb="tab"] {{
        background-color: transparent !important;
        border-radius: 8px !important;
        color: {SLATE_MID} !important;
        font-weight: 600 !important;
        font-size: 0.86rem !important;
        padding: 8px 16px !important;
        border: 1px solid transparent !important;
    }}

    .stTabs [data-baseweb="tab"] p {{
        color: {SLATE_MID} !important;
        font-weight: 600 !important;
    }}

    .stTabs [aria-selected="true"] {{
        background-color: {NAVY} !important;
        border: 1px solid {NAVY} !important;
        color: #FFFFFF !important;
    }}

    .stTabs [aria-selected="true"] p {{
        color: #FFFFFF !important;
    }}

    .stTabs [data-baseweb="tab-highlight"] {{
        display: none !important;
    }}

    div[data-testid="stRadio"] label,
    div[data-testid="stRadio"] p {{
        color: {SLATE_DARK} !important;
    }}

    div[data-testid="stMetric"] {{
        background-color: {BG_CARD} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 12px;
        padding: 14px 16px;
        box-shadow: 0 2px 10px rgba(15, 41, 66, 0.04);
    }}

    div[data-testid="stMetricLabel"] p {{
        font-size: 0.76rem !important;
        color: {SLATE_MID} !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}

    div[data-testid="stMetricValue"] {{
        font-size: 1.55rem !important;
        font-weight: 800 !important;
        color: {NAVY} !important;
    }}

    .stDataFrame {{
        border: 1px solid {BORDER};
        border-radius: 12px;
        overflow: hidden;
        background-color: {BG_CARD};
    }}

    .arch-grid {{
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 14px;
        margin-bottom: 16px;
    }}

    .arch-card {{
        background-color: {BG_CARD};
        border: 1px solid {BORDER};
        border-top: 4px solid {NAVY};
        border-radius: 14px;
        padding: 16px 18px;
        box-shadow: 0 2px 10px rgba(15, 41, 66, 0.04);
    }}

    .arch-card-teal {{
        border-top-color: {TEAL};
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


def style_plotly(fig: go.Figure, height: int = 340, margin: dict | None = None) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor=BG_CARD,
        plot_bgcolor=BG_CARD,
        font=dict(family="Inter, sans-serif", color=SLATE_DARK, size=12),
        legend=dict(font=dict(color=SLATE_DARK, size=11)),
        height=height,
        margin=margin or dict(l=16, r=16, t=26, b=16),
        hoverlabel=dict(bgcolor=NAVY, bordercolor=NAVY, font_color="#FFFFFF"),
        xaxis=dict(
            gridcolor=GRID_COLOR,
            zerolinecolor=GRID_COLOR,
            tickfont=dict(color=SLATE_MID),
            title_font=dict(color=NAVY),
        ),
        yaxis=dict(
            gridcolor=GRID_COLOR,
            zerolinecolor=GRID_COLOR,
            tickfont=dict(color=SLATE_MID),
            title_font=dict(color=NAVY),
        ),
    )
    return fig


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
    return {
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

st.markdown(
    """
    <div class="cmd-header">
        <div>
            <div class="cmd-title">E-commerce Clickstream Analytics</div>
            <div class="cmd-sub">Apache Spark (PySpark 4.3) Medallion Pipeline · Spark SQL · Distributed MLlib · REES46 Nov 2019</div>
        </div>
        <div class="cmd-badges">
            <span class="cmd-pill">67.5M Raw Events</span>
            <span class="cmd-pill">Gold Serving &lt;100 KB</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown(
    f"<div style='font-size:0.95rem;font-weight:800;color:{NAVY};letter-spacing:0.05em;margin-bottom:8px;'>INTERACTIVE FILTERS</div>",
    unsafe_allow_html=True,
)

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

st.sidebar.markdown(
    f"""
    <div class="glass-card" style="margin-top:16px;padding:12px 14px;background-color:{BG_MAIN};">
        <div class="card-kicker">DATASET SCOPE (FULL MONTH)</div>
        <div style="font-size:0.82rem;line-height:1.75;color:{SLATE_DARK};">
            Clean Events: <b>{int(kpis_df['total_events'].iloc[0]):,}</b><br>
            Unique Users (~1%): <b>{int(kpis_df['approx_unique_users'].iloc[0]):,}</b><br>
            Unique Sessions (~1%): <b>{int(kpis_df['approx_unique_sessions'].iloc[0]):,}</b><br>
            Unique Products (~1%): <b>{int(kpis_df['approx_unique_products'].iloc[0]):,}</b>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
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

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Executive Overview",
    "Categories & Brands",
    "Time & Sessions",
    "Spark MLlib Model",
    "Big Data Architecture",
])

with tab1:
    top_l, top_m, top_r = st.columns([1.25, 1.0, 1.15])

    with top_l:
        st.markdown(
            f"""
            <div class="hero-banner">
                <div class="hero-banner-label">Total Filtered Revenue (USD)</div>
                <div class="hero-banner-val">${tot_revenue / 1e6:,.2f}M</div>
                <div class="hero-banner-sub">{tot_purchases:,} Purchases · Avg Item ${avg_item_rev:,.2f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        k1, k2 = st.columns(2)
        with k1:
            st.markdown(
                f"""
                <div class="glass-card">
                    <div class="card-kicker">Overall Conversion</div>
                    <div class="card-val card-val-teal">{overall_conv:.2f}%</div>
                    <div class="card-delta">View → Cart: {view_to_cart:.2f}%</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with k2:
            st.markdown(
                f"""
                <div class="glass-card">
                    <div class="card-kicker">Cart Abandonment</div>
                    <div class="card-val">{cart_abandon:.2f}%</div>
                    <div class="card-delta">Cart → Buy: {cart_to_purchase:.2f}%</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with top_m:
        st.markdown("<div class='section-title'>Cart Conversion Ring</div>", unsafe_allow_html=True)
        ring1 = go.Figure(
            go.Pie(
                labels=["Purchased", "Abandoned"],
                values=[cart_to_purchase, cart_abandon],
                hole=0.68,
                marker=dict(colors=[TEAL, "#E2E8F0"], line=dict(color=BG_CARD, width=2)),
                textinfo="none",
                hovertemplate="%{label}: %{value:.2f}%<extra></extra>",
            )
        )
        ring1.add_annotation(
            text=f"<b>{cart_to_purchase:.1f}%</b><br><span style='font-size:11px;color:{SLATE_MID}'>Converted</span>",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=20, color=NAVY),
        )
        style_plotly(ring1, height=235, margin=dict(l=10, r=10, t=10, b=10))
        ring1.update_layout(
            showlegend=True,
            legend=dict(orientation="h", y=-0.06, x=0.5, xanchor="center", font=dict(color=SLATE_DARK, size=11)),
        )
        st.plotly_chart(ring1, use_container_width=True, theme=None)

    with top_r:
        st.markdown("<div class='section-title'>Category Revenue Share</div>", unsafe_allow_html=True)
        top_cats = cat_filtered.head(4).copy()
        other_rev = cat_filtered.iloc[4:]["revenue"].sum()
        if other_rev > 0:
            top_cats = pd.concat(
                [top_cats[["main_category", "revenue"]], pd.DataFrame([{"main_category": "other", "revenue": other_rev}])],
                ignore_index=True,
            )
        ring2 = go.Figure(
            go.Pie(
                labels=top_cats["main_category"],
                values=top_cats["revenue"],
                hole=0.66,
                marker=dict(colors=[NAVY, TEAL, NAVY_SOFT, SLATE_LIGHT, "#DCE4EE"], line=dict(color=BG_CARD, width=2)),
                textinfo="none",
                hovertemplate="%{label}: $%{value:,.0f} (%{percent})<extra></extra>",
            )
        )
        lead_cat = cat_filtered.iloc[0]["main_category"] if not cat_filtered.empty else "N/A"
        lead_pct = (cat_filtered.iloc[0]["revenue"] * 100.0 / tot_revenue) if tot_revenue else 0.0
        ring2.add_annotation(
            text=f"<b>{lead_pct:.0f}%</b><br><span style='font-size:11px;color:{SLATE_MID}'>{lead_cat}</span>",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=19, color=NAVY),
        )
        style_plotly(ring2, height=235, margin=dict(l=10, r=10, t=10, b=10))
        ring2.update_layout(
            legend=dict(orientation="v", y=0.5, x=1.02, font=dict(color=SLATE_DARK, size=11)),
        )
        st.plotly_chart(ring2, use_container_width=True, theme=None)

    bot_l, bot_r = st.columns([1.05, 1.35])

    with bot_l:
        st.markdown("<div class='section-title'>Daily Conversion Rate (%)</div>", unsafe_allow_html=True)
        conv_fig = go.Figure(
            go.Scatter(
                x=filtered_daily["event_date"],
                y=filtered_daily["conversion_pct"],
                mode="lines",
                fill="tozeroy",
                line=dict(color=TEAL, width=2.5),
                fillcolor="rgba(15, 118, 110, 0.12)",
                hovertemplate="%{x|%b %d}: %{y:.2f}%<extra></extra>",
            )
        )
        style_plotly(conv_fig, height=245, margin=dict(l=14, r=14, t=14, b=14))
        conv_fig.update_yaxes(title="Conv %")
        st.plotly_chart(conv_fig, use_container_width=True, theme=None)

        st.markdown("<div class='section-title'>Clickstream Conversion Funnel</div>", unsafe_allow_html=True)
        funnel_fig = go.Figure(
            go.Funnel(
                y=["Product Views", "Add to Cart", "Purchases"],
                x=[tot_views, tot_carts, tot_purchases],
                textinfo="value+percent initial",
                marker=dict(color=[NAVY, NAVY_SOFT, TEAL]),
                textfont=dict(color="#FFFFFF", size=12),
            )
        )
        style_plotly(funnel_fig, height=225, margin=dict(l=10, r=14, t=10, b=10))
        st.plotly_chart(funnel_fig, use_container_width=True, theme=None)

    with bot_r:
        st.markdown("<div class='section-title'>Daily Revenue &amp; 7-Day Rolling Trend</div>", unsafe_allow_html=True)
        rev_fig = go.Figure()
        rev_fig.add_trace(
            go.Bar(
                x=filtered_daily["event_date"],
                y=filtered_daily["revenue"],
                name="Daily Revenue ($)",
                marker=dict(color="#CBD5E1", line=dict(color="#94A3B8", width=0.5)),
                hovertemplate="%{x|%b %d}: $%{y:,.0f}<extra></extra>",
            )
        )
        rev_fig.add_trace(
            go.Scatter(
                x=filtered_daily["event_date"],
                y=filtered_daily["rolling_7d_revenue"],
                name="7-Day Rolling Avg ($)",
                mode="lines+markers",
                line=dict(color=NAVY, width=3),
                marker=dict(size=5, color=TEAL),
                hovertemplate="%{x|%b %d} Avg: $%{y:,.0f}<extra></extra>",
            )
        )
        style_plotly(rev_fig, height=405, margin=dict(l=16, r=16, t=34, b=16))
        rev_fig.update_layout(
            yaxis_title="Revenue (USD)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color=SLATE_DARK, size=11)),
        )
        st.plotly_chart(rev_fig, use_container_width=True, theme=None)

        peak_day_row = filtered_daily.loc[filtered_daily["revenue"].idxmax()]
        st.markdown(
            f"""
            <div class="insight-box">
                <b style="color:{NAVY};">Executive Finding:</b> View-to-Cart is <b>{view_to_cart:.2f}%</b> and Cart-to-Purchase is <b>{cart_to_purchase:.2f}%</b>, leaving <b>{cart_abandon:.2f}%</b> cart abandonment.
                Peak revenue hit <b>${peak_day_row['revenue']:,.2f}</b> on <b>{peak_day_row['event_date'].strftime('%Y-%m-%d')}</b> at <b>{peak_day_row['conversion_pct']:.2f}%</b> conversion.
            </div>
            """,
            unsafe_allow_html=True,
        )

with tab2:
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("<div class='section-title'>Revenue by Main Category</div>", unsafe_allow_html=True)
        cat_rev_fig = px.bar(
            cat_filtered.head(12).sort_values("revenue", ascending=True),
            x="revenue",
            y="main_category",
            orientation="h",
            color="conversion_pct",
            color_continuous_scale=[[0.0, "#CBD5E1"], [0.5, NAVY_SOFT], [1.0, NAVY]],
            labels={"revenue": "Revenue (USD)", "main_category": "Category", "conversion_pct": "Conv %"},
        )
        style_plotly(cat_rev_fig, height=430)
        st.plotly_chart(cat_rev_fig, use_container_width=True, theme=None)

    with col_b:
        st.markdown(
            f"<div class='section-title'>Top Brands in '{selected_brand_category}' (SQL JOIN + DENSE_RANK)</div>",
            unsafe_allow_html=True,
        )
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
            color_continuous_scale=[[0.0, "#CBD5E1"], [0.55, TEAL], [1.0, NAVY]],
            labels={
                "brand_revenue": "Brand Revenue (USD)",
                "brand": "Brand",
                "brand_conversion_pct": "Conv %",
            },
        )
        brand_fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", textfont=dict(color=SLATE_DARK))
        style_plotly(brand_fig, height=430, margin=dict(l=16, r=48, t=26, b=16))
        st.plotly_chart(brand_fig, use_container_width=True, theme=None)

    st.markdown("<div class='section-title'>Category Funnel Breakdown</div>", unsafe_allow_html=True)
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
    st.markdown("<div class='section-title'>Hourly vs. Day-of-Week Activity Matrix (UTC)</div>", unsafe_allow_html=True)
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
        color_continuous_scale=[[0.0, "#F1F5F9"], [0.45, "#94A3B8"], [0.75, TEAL], [1.0, NAVY]],
        labels=dict(x="Hour of Day (UTC)", y="Day of Week", color=heat_metric),
    )
    style_plotly(heat_fig, height=350)
    st.plotly_chart(heat_fig, use_container_width=True, theme=None)

    s_left, s_right = st.columns([1.35, 1.0])

    with s_left:
        st.markdown("<div class='section-title'>Session Duration vs. Conversion Rate</div>", unsafe_allow_html=True)
        sess_fig = go.Figure()
        sess_fig.add_trace(
            go.Bar(
                x=session_buckets_df["duration_bucket"],
                y=session_buckets_df["session_count"],
                name="Total Sessions",
                marker=dict(color="#CBD5E1"),
                yaxis="y1",
            )
        )
        sess_fig.add_trace(
            go.Scatter(
                x=session_buckets_df["duration_bucket"],
                y=session_buckets_df["conversion_rate_pct"],
                name="Conversion Rate (%)",
                mode="lines+markers",
                line=dict(color=TEAL, width=3),
                marker=dict(size=7, color=NAVY),
                yaxis="y2",
            )
        )
        style_plotly(sess_fig, height=355)
        sess_fig.update_layout(
            xaxis_title="Session Duration Bucket",
            yaxis=dict(title="Sessions", side="left", gridcolor=GRID_COLOR, tickfont=dict(color=SLATE_MID), title_font=dict(color=NAVY)),
            yaxis2=dict(title="Conversion %", overlaying="y", side="right", showgrid=False, tickfont=dict(color=TEAL), title_font=dict(color=TEAL)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color=SLATE_DARK, size=11)),
        )
        st.plotly_chart(sess_fig, use_container_width=True, theme=None)

    with s_right:
        st.markdown("<div class='section-title'>Converted vs. Non-Converted Sessions</div>", unsafe_allow_html=True)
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
        st.markdown(
            f"""
            <div class="insight-box">
                <b style="color:{NAVY};">Behavioral Sweet Spot:</b> Sessions lasting <b>1–15 minutes</b> reach <b>10.14%–10.98%</b> conversion, compared to just <b>0.07%</b> for single-event (0s) bounces.
            </div>
            """,
            unsafe_allow_html=True,
        )

with tab4:
    m_row = ml_models_df[ml_models_df["model"] == selected_ml_model].iloc[0]

    ml_k1, ml_k2, ml_k3, ml_k4, ml_k5 = st.columns([1.2, 1, 1, 1, 1])
    with ml_k1:
        st.markdown(
            f"""
            <div class="hero-banner" style="padding:14px 16px;margin-bottom:0;">
                <div class="hero-banner-label">{selected_ml_model} · ROC-AUC</div>
                <div class="hero-banner-val" style="font-size:1.85rem;">{m_row['roc_auc']:.4f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    ml_k2.metric("PR-AUC", f"{m_row['pr_auc']:.4f}")
    ml_k3.metric("Recall", f"{m_row['recall'] * 100:.2f}%")
    ml_k4.metric("Precision", f"{m_row['precision'] * 100:.2f}%")
    ml_k5.metric("F1-Score", f"{m_row['f1_score']:.4f}")

    st.markdown("")
    ml_left, ml_right = st.columns(2)

    with ml_left:
        st.markdown("<div class='section-title'>Spark MLlib Model Benchmark</div>", unsafe_allow_html=True)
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
            color_discrete_sequence=[NAVY, TEAL, SLATE_LIGHT],
        )
        style_plotly(comp_fig, height=375)
        comp_fig.update_layout(
            yaxis_range=[0, 1.08],
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color=SLATE_DARK, size=11)),
        )
        st.plotly_chart(comp_fig, use_container_width=True, theme=None)

    with ml_right:
        st.markdown(f"<div class='section-title'>Confusion Matrix — {selected_ml_model}</div>", unsafe_allow_html=True)
        cm_matrix = [
            [int(m_row["tn"]), int(m_row["fp"])],
            [int(m_row["fn"]), int(m_row["tp"])],
        ]
        cm_fig = px.imshow(
            cm_matrix,
            x=["Predicted: No Buy (0)", "Predicted: Buy (1)"],
            y=["Actual: No Buy (0)", "Actual: Buy (1)"],
            text_auto=",",
            color_continuous_scale=[[0.0, "#F1F5F9"], [0.5, NAVY_SOFT], [1.0, NAVY]],
        )
        style_plotly(cm_fig, height=375)
        st.plotly_chart(cm_fig, use_container_width=True, theme=None)

    fi_left, fi_right = st.columns([1.25, 1.0])

    with fi_left:
        st.markdown(
            f"<div class='section-title'>Top Feature Importances ({ml_fi_df['model'].iloc[0]})</div>",
            unsafe_allow_html=True,
        )
        fi_fig = px.bar(
            ml_fi_df.tail(10),
            x="importance",
            y="feature",
            orientation="h",
            text_auto=".3f",
            color="importance",
            color_continuous_scale=[[0.0, "#CBD5E1"], [0.55, TEAL], [1.0, NAVY]],
            labels={"importance": "Importance Score", "feature": "Feature"},
        )
        style_plotly(fi_fig, height=350)
        fi_fig.update_layout(showlegend=False)
        st.plotly_chart(fi_fig, use_container_width=True, theme=None)

    with fi_right:
        st.markdown("<div class='section-title'>All Models Benchmark Table</div>", unsafe_allow_html=True)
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
        st.markdown(
            f"""
            <div class="insight-box">
                <b style="color:{NAVY};">ML Takeaway:</b> GBT leads with <b>0.9304 ROC-AUC</b>, <b>0.4968 PR-AUC</b> (~9x random baseline), and <b>86.87% Recall</b>.
                Random Forest achieves the top <b>F1-Score (0.5157)</b> at <b>3.8x faster</b> training speed (56.2s vs. 215.1s).
            </div>
            """,
            unsafe_allow_html=True,
        )

with tab5:
    st.markdown("<div class='section-title'>Bronze–Silver–Gold Medallion Architecture</div>", unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="arch-grid">
            <div class="arch-card">
                <div class="card-kicker">LAYER 01 · BRONZE (RAW)</div>
                <div class="card-val">8.39 GB CSV</div>
                <div class="card-delta" style="margin-top:8px;line-height:1.55;">
                    67,501,979 raw events · Explicit StructType schema · Single-pass quality audit in 81.68s
                </div>
            </div>
            <div class="arch-card arch-card-teal">
                <div class="card-kicker" style="color:{TEAL};">LAYER 02 · SILVER (CLEANED)</div>
                <div class="card-val card-val-teal">3.16 GB Parquet (-62.4%)</div>
                <div class="card-delta" style="margin-top:8px;line-height:1.55;">
                    67,213,463 clean rows (99.57%) · 30 daily Snappy partitions · 0 nulls remaining
                </div>
            </div>
            <div class="arch-card">
                <div class="card-kicker">LAYER 03 · GOLD (SERVING)</div>
                <div class="card-val">&lt; 100 KB (11 CSVs)</div>
                <div class="card-delta" style="margin-top:8px;line-height:1.55;">
                    Spark SQL Window Functions, Joins, HLL++, and Leakage-Free Spark MLlib outputs
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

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
        f"""
        <div class="insight-box" style="margin-top:14px;">
            <b style="color:{NAVY};">Spark 4.3 Engineering Optimizations:</b><br>
            • <b>Schema Enforcement:</b> Explicit <code>StructType</code> avoids double-scanning 8.39 GB CSV.<br>
            • <b>Partition Pruning:</b> 30 daily Snappy Parquet folders reduce storage by <b>62.4%</b> and power 4.9–9.4s queries.<br>
            • <b>AQE &amp; HyperLogLog++:</b> Adaptive coalescing + <code>approx_count_distinct</code> prevent JVM OOM on 13.7M session UUIDs.<br>
            • <b>Zero-Leakage MLlib:</b> Strictly pre-purchase session features with inverse-frequency <code>weightCol</code>.
        </div>
        """,
        unsafe_allow_html=True,
    )