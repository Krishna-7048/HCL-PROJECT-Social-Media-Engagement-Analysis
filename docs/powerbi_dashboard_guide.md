# Power BI Dashboard Guide & `.pbix` Compilation Steps

> **Environment Note**: Power BI Desktop is not installed in this build environment, so a compiled binary `.pbix` cannot be generated headlessly without Power BI Desktop. Instead, this repository provides:
> 1. Power BI Project scaffolding (`powerbi/SocialMediaEngagement.pbip` + `.Report` + `.SemanticModel`)
> 2. Complete Power Query M scripts (`powerbi/power_query_m_scripts.pq`)
> 3. Production DAX measures (`powerbi/dax_measures.dax`)
> 4. Ready-to-import star-schema CSVs (`data/cleaned/star_schema/*.csv`) and Oracle views (`sql/oracle/04_analytical_views.sql`)
> 5. Live interactive equivalents (`dashboard/app.py` in Streamlit and `dashboard/interactive_dashboard.html` standalone)

## Building & Saving `.pbix` in Power BI Desktop
1. **Open Power BI Desktop** → **Get Data → Text/CSV** (or **Oracle Database** pointing to `VW_PBI_ENGAGEMENT_MASTER`).
2. Load the 5 star-schema tables from `data/cleaned/star_schema/` using `powerbi/power_query_m_scripts.pq`:
   - `fact_post_engagement`
   - `dim_channel`
   - `dim_category`
   - `dim_content_type`
   - `dim_datetime`
3. **Verify Star-Schema Relationships** (Model View, Many-to-One `* : 1`, Single cross-filter direction):
   - `fact_post_engagement[channel_key]` → `dim_channel[channel_key]`
   - `fact_post_engagement[category_key]` → `dim_category[category_key]`
   - `fact_post_engagement[content_type_key]` → `dim_content_type[content_type_key]`
   - `fact_post_engagement[datetime_key]` → `dim_datetime[datetime_key]`
4. **Create DAX Measures** from `powerbi/dax_measures.dax` (`Avg Post Engagement Rate (%)`, `Median Engagement Rate (%)`, `Portfolio Weighted ER (%)`, `Baseline ER Excl Outliers (%)`, `Content Type ER Rank`).
5. **Configure Visuals & Drill-Down**:
   - **KPI Cards**: `Active Posts`, `Total Views`, `Avg Post Engagement Rate (%)`, `Median Engagement Rate (%)`, `Viral Outlier Posts`.
   - **Slicers**: `dim_category[domain]`, `dim_channel[platform]`, `dim_content_type[content_type]`, `fact_post_engagement[is_viral_outlier]`, `fact_post_engagement[is_zero_view]`, `dim_datetime[month_name]`.
   - **Matrix Heatmap**: Rows = `dim_datetime[day_of_week_name]` (sorted by `day_of_week_num`), Columns = `dim_datetime[hour_of_day]`, Values = `Avg Post Engagement Rate (%)` with conditional background color scale.
   - **Clustered Bar Chart (Top Content Types)**: Axis = `dim_content_type[content_type]`, Values = `Avg Post Engagement Rate (%)` & `Median Engagement Rate (%)`, sorted descending.
   - **Drill-Down Hierarchy Visual**: Hierarchy `dim_category[domain]` → `dim_category[subcategory]` → `dim_content_type[content_type]` → `fact_post_engagement[post_title]` with Drill Mode enabled.
6. **File → Save As** → `powerbi/SocialMediaEngagement.pbix`.
