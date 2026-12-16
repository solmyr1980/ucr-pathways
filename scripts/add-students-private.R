#!/usr/bin/env Rscript

# Register every new JSON record already placed in private/student-records.

args <- commandArgs(trailingOnly = TRUE)
quiet <- "--quiet" %in% args
validate_only <- length(args) == 2L && identical(args[[1]], "--validate-only")
known <- validate_only | args == "--quiet"
if (any(!known)) stop("Unknown argument: ", args[!known][[1]])

script_argument <- grep("^--file=", commandArgs(trailingOnly = FALSE), value = TRUE)
if (!length(script_argument)) stop("Run this file with Rscript.")
script_path <- normalizePath(sub("^--file=", "", script_argument[[1]]), winslash = "/", mustWork = TRUE)
repo_root <- normalizePath(file.path(dirname(script_path), ".."), winslash = "/", mustWork = TRUE)

if (!requireNamespace("jsonlite", quietly = TRUE)) {
  stop("Install the jsonlite package before using the private student workflow.")
}
if (!requireNamespace("openssl", quietly = TRUE)) {
  stop("Install the openssl package before using the private student workflow.")
}

source(file.path(repo_root, "pilot", "shiny", "student-data.R"), local = TRUE)
source(file.path(repo_root, "scripts", "student-private-workflow.R"), local = TRUE)

# Production checks the finished file without initializing a dataset or issuing codes.
if (validate_only) {
  path <- args[[2]]
  record <- read_student_json(path, "student record")
  validate_student_record(record, tools::file_path_sans_ext(basename(path)), "private")
  validate_student_record_mechanically(repo_root, path)
  quit(status = 0)
}

result <- register_unindexed_student_records(repo_root)
if (!length(result$records)) {
  if (!quiet) {
    cat(
      "No new student records were found in private/student-records.\n",
      "No student records or access codes were added; the complete private code sheet is current.\n",
      sep = ""
    )
  }
  quit(status = 0)
}

if (quiet) {
  cat(result$codeSheet, "\n", sep = "")
} else {
  if (isTRUE(result$migratedPrivateDataset)) {
    cat("Existing private dataset migrated to cumulative production mode; existing records and access codes preserved.\n\n")
  }
  cat(
    "New student records registered.\n",
    "Records registered: ", length(result$records), "\n",
    "No deployment has occurred yet.\n\n",
    sep = ""
  )
  for (record in result$records) {
    cat(record$recordId, ": ", record$accessCode, "\n", sep = "")
  }
  cat(
    "\nComplete private code sheet: ", result$codeSheet, "\n",
    "Deploy successfully before distributing these access codes.\n",
    sep = ""
  )
}
