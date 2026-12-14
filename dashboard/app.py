"""Live Interactive Dashboard (Streamlit) for Social Media Engagement Analysis.

Run with:
    streamlit run dashboard/app.py
"""

from __future__ import annotations

from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Sports & Entertainment Social Media Engagement",
    page_icon="📊",
    layout="wide",
)

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "cleaned" / "social_posts_cleaned.csv"
QUARANTINE_PATH = Path(__file__).resolve().parent.parent / "data" / "cleaned" / "social_posts_quarantine.csv"


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(DATA_PATH)
    q_df = pd.read_csv(QUARANTINE_PATH)
    return df, q_df


def main() -> None:
    df, q_df = load_data()

    st.title("Sports & Entertainment — Social Media Engagement Dashboard")
    st.caption(
        "Interactive analytics mirror of the Oracle Star Schema & Power BI model "
        "(with slicers, Day × Hour heatmap, content-type rankings, and drill-down)."
    )

    # Sidebar Slicers (mirroring Power BI slicers)
    st.sidebar.header("Dashboard Slicers")
    domains = sorted(df["domain"].unique())
    selected_domains = st.sidebar.multiselect("Domain", domains, default=domains)

    platforms = sorted(df["platform"].unique())
    selected_platforms = st.sidebar.multiselect("Platform", platforms, default=platforms)

    ctypes = sorted(df["content_type"].unique())
    selected_ctypes = st.sidebar.multiselect("Content Type", ctypes, default=ctypes)

    exclude_outliers = st.sidebar.checkbox("Exclude Viral Outliers", value=False)
    exclude_zero_views = st.sidebar.checkbox("Exclude Zero-View Posts", value=False)

    filtered = df[
        df["domain"].isin(selected_domains)
        & df["platform"].isin(selected_platforms)
        & df["content_type"].isin(selected_ctypes)
    ]
    if exclude_outliers:
        filtered = filtered[~filtered["is_viral_outlier"]]
    if exclude_zero_views:
        filtered = filtered[~filtered["is_zero_view"]]

    if filtered.empty:
        st.warning("No posts match the current slicer selection.")
        return

    # KPI Row
    total_posts = len(filtered)
    total_views = int(filtered["views"].sum())
    total_eng = int(filtered["total_engagements"].sum())
    mean_er = float(filtered["engagement_rate_pct"].mean())
    median_er = float(filtered["engagement_rate_pct"].median())
    weighted_er = (total_eng / total_views * 100.0) if total_views > 0 else 0.0
    viral_cnt = int(filtered["is_viral_outlier"].sum())

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Active Posts", f"{total_posts:,}")
    c2.metric("Total Views", f"{total_views:,}")
    c3.metric("Mean Engagement Rate", f"{mean_er:.2f}%")
    c4.metric("Median Engagement Rate", f"{median_er:.2f}%")
    c5.metric("Viral Outliers", f"{viral_cnt}", delta=f"Weighted ER {weighted_er:.2f}%")

    tab1, tab2, tab3 = st.tabs(["Overview & Rankings", "Posting Time Heatmap", "Drill-Down & 10-Post Audit"])

    with tab1:
        col_left, col_right = st.columns(2)
        with col_left:
            st.subheader("Top Content Types Ranked (Mean vs Median ER %)")
            ct_rank = (
                filtered.groupby("content_type", as_index=False)
                .agg(
                    posts=("post_id", "count"),
                    mean_er_pct=("engagement_rate_pct", "mean"),
                    median_er_pct=("engagement_rate_pct", "median"),
                    total_views=("views", "sum"),
                )
                .sort_values("mean_er_pct", ascending=False)
            )
            chart_ct = (
                alt.Chart(ct_rank)
                .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
                .encode(
                    x=alt.X("mean_er_pct:Q", title="Mean Engagement Rate (%)"),
                    y=alt.Y("content_type:N", sort="-x", title="Content Type"),
                    color=alt.Color("mean_er_pct:Q", scale=alt.Scale(scheme="blues"), legend=None),
                    tooltip=["content_type", "posts", alt.Tooltip("mean_er_pct:Q", format=".2f"), alt.Tooltip("median_er_pct:Q", format=".2f"), "total_views"],
                )
                .properties(height=320)
            )
            st.altair_chart(chart_ct, use_container_width=True)

        with col_right:
            st.subheader("Domain & Subcategory Breakdown")
            sub_df = (
                filtered.groupby(["domain", "subcategory"], as_index=False)
                .agg(
                    posts=("post_id", "count"),
                    mean_er_pct=("engagement_rate_pct", "mean"),
                    total_views=("views", "sum"),
                )
                .sort_values("mean_er_pct", ascending=False)
            )
            chart_sub = (
                alt.Chart(sub_df)
                .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
                .encode(
                    x=alt.X("mean_er_pct:Q", title="Mean Engagement Rate (%)"),
                    y=alt.Y("subcategory:N", sort="-x", title="Subcategory"),
                    color=alt.Color("domain:N", title="Domain"),
                    tooltip=["domain", "subcategory", "posts", alt.Tooltip("mean_er_pct:Q", format=".2f"), "total_views"],
                )
                .properties(height=320)
            )
            st.altair_chart(chart_sub, use_container_width=True)

    with tab2:
        st.subheader("Best Posting Day & Hour Heatmap (Mean Engagement Rate %)")
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        hm_df = (
            filtered[filtered["views"] > 0]
            .groupby(["day_of_week_name", "hour_of_day"], as_index=False)
            .agg(mean_er_pct=("engagement_rate_pct", "mean"), post_count=("post_id", "count"))
        )
        heatmap = (
            alt.Chart(hm_df)
            .mark_rect()
            .encode(
                x=alt.X("hour_of_day:O", title="Hour of Day (UTC)"),
                y=alt.Y("day_of_week_name:N", sort=day_order, title="Day of Week"),
                color=alt.Color("mean_er_pct:Q", scale=alt.Scale(scheme="viridis"), title="Mean ER %"),
                tooltip=["day_of_week_name", "hour_of_day", "post_count", alt.Tooltip("mean_er_pct:Q", format=".2f")],
            )
            .properties(height=360)
        )
        st.altair_chart(heatmap, use_container_width=True)

    with tab3:
        st.subheader("Interactive Drill-Down: Subcategory → Content Type → Post")
        drill_sub = st.selectbox("Drill into Subcategory", ["All"] + sorted(filtered["subcategory"].unique()))
        drill_df = filtered if drill_sub == "All" else filtered[filtered["subcategory"] == drill_sub]
        st.dataframe(
            drill_df[
                [
                    "post_id",
                    "post_title",
                    "domain",
                    "subcategory",
                    "content_type",
                    "day_of_week_name",
                    "hour_of_day",
                    "views",
                    "likes",
                    "comments",
                    "shares",
                    "total_engagements",
                    "engagement_rate_pct",
                    "is_zero_view",
                    "is_viral_outlier",
                ]
            ].sort_values("engagement_rate_pct", ascending=False),
            use_container_width=True,
            height=340,
        )

        st.subheader("Quarantined Rows (Data Quality Audit)")
        st.dataframe(q_df[["post_id", "post_status", "views", "likes", "dq_failure_reason"]], use_container_width=True)


if __name__ == "__main__":
    main()
