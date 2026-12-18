# Power BI Desktop

1. Run the Python pipeline.
2. In Power BI Desktop, choose Get Data > Text/CSV and import outputs/cleaned_data.csv. Rename the table Fact.
3. Set date columns to Date/DateTime, measures to Decimal/Whole Number and identifiers to Whole Number or Text as appropriate.
4. Create each measure in measures.dax individually using New measure. Format ratio measures as Percentage.
5. Add KPI cards, a slicer for the dashboard dimension, and charts based on the relevant outputs CSVs.
6. If importing pre-aggregated reports, treat them as separate summary tables rather than joining different grains blindly.

No .pbix file is supplied; the CSVs and editable DAX are import-ready, but Power BI Desktop must be used to create and test the report.
