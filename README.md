# csv-dedupe

`csv-dedupe` reads a headered CSV file and writes the first occurrence of each distinct row. Use `--keys` to deduplicate by selected columns instead, for example when repeated records differ in fields you want to keep. It requires Python 3.12 or newer.

Create `contacts.csv`:

```csv
name,email
Ada,ada@example.com
Linus,linus@example.com
Ada,ada@example.com
```

Run:

```text
python entry.py --input contacts.csv --output unique.csv --keys name,email
```

The command prints:

```text
kept 2 rows; removed 1 duplicate
```

## Usage

```text
python entry.py --input INPUT.csv --output OUTPUT.csv [--keys COLUMN[,COLUMN...]] [--encoding ENCODING]
```

- `--input` and `--output` are required CSV paths. Use `-` for standard input or standard output, respectively.
- `--keys` is an optional comma-separated list of header names. Without it, complete rows are compared. Names must be non-empty and match exactly one header column; matching is case-sensitive.
- `--encoding` sets the file encoding and defaults to `utf-8`.

The first row is required and treated as the header; it is written once. The first row for each key is retained, in input order. Field values are compared as parsed strings without case or whitespace normalization. Each data row must have the same number of fields as the header. Output is written as CSV with CRLF line endings; original quoting and line endings are not preserved. Input and output paths must refer to different files. The set of distinct keys is held in memory.

<!-- verified: 2027-01-01 -->
