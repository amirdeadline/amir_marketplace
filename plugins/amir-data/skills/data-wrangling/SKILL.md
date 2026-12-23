---
name: data-wrangling
description: Validate, normalise, compare and summarise CSV, JSON or YAML data, infer its schema and prepare a short report. Use when a data file will not load, needs cleaning, must be compared with another version, or needs a quick profile before analysis.
---

# Data wrangling

Check the data before changing it, change a copy and account for every row.

## When to use

- A CSV, JSON or YAML file must be checked, cleaned, converted, compared or profiled.
- Two exports of the same data must be reconciled.
- A summary or report depends on a data file whose quality is unknown.

## When not to use

- The data lives in a database and a query answers the question: write the query.
- The file is a log to be searched for a fault: use `log-analysis`.
- The deliverable is a formatted spreadsheet: use a spreadsheet tool, and this skill only for the checks.

## Inputs

- The file or files, and what the data is for.
- For a comparison: the column or columns that identify a row.
- For cleaning: the target rules (types, date format, units, null markers, duplicates). Ask for all missing rules in one message when a wrong guess would change the meaning; otherwise state the rule you will use.

## Procedure

The helper is `scripts/datacheck.py` in this skill's directory. It needs Python 3.10 or later, never changes its input and prints JSON. YAML needs PyYAML. Run it with `--help` for all options.

1. Look at the file size and the first few lines. Note the delimiter, encoding, header and null markers. If the file may hold personal data or secrets, add `--no-values` to `validate` and `diff`, and do not paste rows into the answer.
2. Validate, then read every error with its line number:

   ```text
   python scripts/datacheck.py validate data.csv
   ```

3. Infer the structure with `schema`, and compare it with what the user or the consuming system expects. Inferred types describe this file only; they are not a contract.
4. Profile with `summary` (CSV, or a JSON or YAML array of objects). Look for unexpected nulls, a key column whose unique count is below the row count, and impossible minimum or maximum values.
5. To compare versions, use `diff old.csv new.csv --key id`, or `diff old.json new.json`. JSON arrays are compared by position, so sort them by a stable key first when order carries no meaning.
6. To clean, write the result to a new file and never over the original. Apply one named rule at a time and record how many rows each rule changed or dropped. Keep these as text unless told otherwise: identifiers with leading zeros, long digit strings, phone numbers and version numbers. Do not guess ambiguous dates such as `03/04/2025`: ask, or find a value in the column that settles the order.
7. Put rejected rows in a separate file with the reason. Do not drop them silently.
8. Report: source file and row count, checks run, problems found, rules applied with counts, rows in against rows out, and open questions. Label any cause you suggest as an inference.

## Validation

- `validate` exits 0 on the output file, or each remaining finding is explained.
- Rows in equals rows out plus rejected plus deduplicated.
- A `diff` between input and output shows only the changes the rules intended.
- Numbers in the report come from tool output, not from reading the file by eye.

## If something fails

- Exit code 1 means problems, differences or unreadable data. Exit code 2 means the request was wrong or a dependency is missing; the `error` field says which.
- Encoding error: find the producing system's encoding and pass `--encoding`. Do not replace undecodable bytes silently.
- PyYAML missing: ask before installing it, or convert the file to JSON where it is available.
- The file is too large for memory: the helper loads whole files, so load the data into a database or process it in a stream, and say which checks were not run.
- The key is not unique: report the duplicates and ask which columns identify a row.

## Done when

The original file is unchanged, the output passes validation, every row is accounted for and the user has the findings with counts.
