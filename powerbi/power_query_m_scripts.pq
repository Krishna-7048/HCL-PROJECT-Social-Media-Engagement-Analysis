// Power Query (M) Scripts for Power BI Desktop Import (INvideos.csv Star Schema)
// Update `BaseFolder` parameter to your local `data\cleaned\star_schema` path.

// ---- Parameter: BaseFolder ----
"C:\\prince\\data\\cleaned\\star_schema" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

// ---- Query: fact_post_engagement ----
let
    Source = Csv.Document(File.Contents(BaseFolder & "\\fact_post_engagement.csv"), [Delimiter=",", Columns=23, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"post_key", Int64.Type},
        {"post_id", type text},
        {"channel_key", Int64.Type},
        {"category_key", Int64.Type},
        {"content_type_key", Int64.Type},
        {"datetime_key", Int64.Type},
        {"post_title", type text},
        {"published_at_utc", type datetime},
        {"trending_date_iso", type text},
        {"views", Int64.Type},
        {"likes", Int64.Type},
        {"dislikes", Int64.Type},
        {"comments", Int64.Type},
        {"total_engagements", Int64.Type},
        {"engagement_rate_pct", type number},
        {"weighted_engagement_rate_pct", type number},
        {"like_ratio_pct", type number},
        {"comments_disabled", type logical},
        {"ratings_disabled", type logical},
        {"is_zero_view", type logical},
        {"is_viral_outlier", type logical},
        {"outlier_reason", type text},
        {"post_status", type text}
    })
in
    TypedTable
