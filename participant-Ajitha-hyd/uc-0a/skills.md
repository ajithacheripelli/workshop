skills:
  - name: classify_complaint
    description: Classifies a single citizen complaint row by determining its category, priority, reason, and flag.
    input: A single citizen complaint row (typically containing a description string).
    output: A structured output containing four fields - category (exact string match), priority (Urgent/Standard/Low), reason (single sentence with specific words cited), and flag (NEEDS_REVIEW or blank).
    error_handling: If input format is completely invalid or missing, category should be Other and flag should be NEEDS_REVIEW.

  - name: batch_classify
    description: Reads an input CSV containing multiple citizen complaints, applies the classify_complaint skill per row, and writes the results to an output CSV.
    input: File path to the input CSV file.
    output: Writes parsed results into an output CSV file and returns the file path of the output file.
    error_handling: If the input file is not found, log a file not found error. If a row fails to parse, it should still emit the row with category Other and flag NEEDS_REVIEW to prevent failure.
