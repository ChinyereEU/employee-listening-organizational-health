# ============================================================
# Employee Listening and Organizational Health Analytics
# Script: 09_export_processed_csvs.R
# Purpose: Reproducibly export data/processed/*.xlsx to CSV
#          so downstream Python scripts have a documented source.
#
# Note: Original synthetic .xlsx files are treated as read-only.
# ============================================================

library(readxl)
library(readr)

processed_dir <- "data/processed"

datasets <- c(
  "employee_population",
  "survey_population",
  "survey_responses"
)

for (name in datasets) {
  xlsx_path <- file.path(processed_dir, paste0(name, ".xlsx"))
  csv_path <- file.path(processed_dir, paste0(name, ".csv"))

  stopifnot(
    "Expected Excel dataset not found." = file.exists(xlsx_path)
  )

  df <- readxl::read_xlsx(xlsx_path)
  readr::write_csv(df, csv_path, na = "")

  message(sprintf("Exported %s (%d rows, %d cols)", csv_path, nrow(df), ncol(df)))
}
