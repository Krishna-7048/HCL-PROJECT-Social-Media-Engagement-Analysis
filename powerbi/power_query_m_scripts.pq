// Power Query (M) Scripts for Power BI Desktop Import
// Update `BaseFolder` parameter to your local `data\cleaned\star_schema` path,
// or swap `Csv.Document` for `Oracle.Database(...)` pointing to VW_PBI_* views.

// ---- Parameter: BaseFolder ----
"C:\\prince\\data\\cleaned\\star_schema" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

// ---- Query: fact_post_engagement ----
let
    Source = Csv.Document(File.Contents(BaseFolder & "\\fact_post_engagement.csv"), [Delimiter=",", Columns=22, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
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
        {"duration_sec", Int64.Type},
        {"views", Int64.Type},
        {"likes", Int64.Type},
        {"comments", Int64.Type},
        {"shares", Int64.Type},
        {"saves", Int64.Type},
        {"total_engagements", Int64.Type},
        {"engagement_rate_pct", type number},
        {"weighted_engagement_rate_pct", type number},
        {"virality_share_rate_pct", type number},
        {"is_zero_view", type logical},
        {"is_viral_outlier", type logical},
        {"outlier_reason", type text},
        {"post_status", type text}
    })
in
    TypedTable

// ---- Query: dim_channel ----
let
    Source = Csv.Document(File.Contents(BaseFolder & "\\dim_channel.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"channel_key", Int64.Type},
        {"channel_id", type text},
        {"channel_name", type text},
        {"platform", type text}
    })
in
    TypedTable

// ---- Query: dim_category ----
let
    Source = Csv.Document(File.Contents(BaseFolder & "\\dim_category.csv"), [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"category_key", Int64.Type},
        {"domain", type text},
        {"subcategory", type text}
    })
in
    TypedTable

// ---- Query: dim_content_type ----
let
    Source = Csv.Document(File.Contents(BaseFolder & "\\dim_content_type.csv"), [Delimiter=",", Columns=2, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"content_type_key", Int64.Type},
        {"content_type", type text}
    })
in
    TypedTable

// ---- Query: dim_datetime ----
let
    Source = Csv.Document(File.Contents(BaseFolder & "\\dim_datetime.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"datetime_key", Int64.Type},
        {"published_date", type date},
        {"year", Int64.Type},
        {"quarter", Int64.Type},
        {"month_num", Int64.Type},
        {"month_name", type text},
        {"day_of_week_num", Int64.Type},
        {"day_of_week_name", type text},
        {"hour_of_day", Int64.Type},
        {"time_slot", type text},
        {"is_weekend", type logical}
    })
in
    TypedTable
