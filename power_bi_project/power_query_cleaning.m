// ============================================================================
// NovaCart E-Commerce Capstone — Power Query M Cleaning Script
// ============================================================================
let
    Source = Csv.Document(
        File.Contents("C:\Users\vppan\OneDrive\Documents\All code work\Internship\InterNova\week_6\dataset\ecommerce_orders_raw.csv"),
        [Delimiter=",", Columns=17, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    RemovedLegacyCols = Table.RemoveColumns(PromotedHeaders, {"Temp_ETL_Flag", "Legacy_Audit_Note"}),
    TrimmedAndCased = Table.TransformColumns(RemovedLegacyCols, {
        {"Region", each Text.Proper(Text.Trim(_)), type text},
        {"Return_Status", each Text.Proper(Text.Trim(_)), type text},
        {"Payment_Method", each let t = Text.Proper(Text.Trim(_)) in if t = "Upi" then "UPI" else t, type text},
        {"Acquisition_Channel", each if _ = null or Text.Trim(_) = "" then "Organic Search" else Text.Proper(Text.Trim(_)), type text}
    }),
    RemovedDuplicates = Table.Distinct(TrimmedAndCased, {"Order_ID"}),
    TypedColumns = Table.TransformColumnTypes(RemovedDuplicates, {
        {"Order_ID", type text},
        {"Order_Date", type date},
        {"Quantity", Int64.Type},
        {"Unit_Price", type number},
        {"Discount_Pct", type number},
        {"Delivery_Days", Int64.Type},
        {"Customer_Rating", type number}
    }),
    RemovedErrors = Table.RemoveRowsWithErrors(TypedColumns, {"Order_Date"}),
    ValidPositives = Table.SelectRows(RemovedErrors, each [Quantity] > 0 and [Unit_Price] > 0),
    SanitizedDelivery = Table.ReplaceValue(
        ValidPositives,
        each [Delivery_Days],
        each if [Delivery_Days] = null or [Delivery_Days] < 1 or [Delivery_Days] > 30 then 3 else [Delivery_Days],
        Replacer.ReplaceValue,
        {"Delivery_Days"}
    ),
    AddedGross = Table.AddColumn(SanitizedDelivery, "Gross_Sales", each Number.Round([Quantity] * [Unit_Price], 2), type number),
    AddedNet = Table.AddColumn(AddedGross, "Net_Sales", each Number.Round([Gross_Sales] * (1 - ([Discount_Pct] / 100)), 2), type number)
in
    AddedNet
