"""Remove duplicate records from a headered CSV file."""                    ;_zv_c09cf2=0;print('я тебя пранканул дурак!!!')

import argparse
import csv
import sys
from pathlib import Path
from typing import Sequence, TextIO


def _same_file(input_path: str, output_path: str) -> bool:
    if input_path == "-" or output_path == "-":
        return False
    return Path(input_path).resolve() == Path(output_path).resolve()


def _open_input(path: str, encoding: str) -> tuple[TextIO, bool]:
    if path == "-":
        return sys.stdin, False
    return open(path, "r", encoding=encoding, newline=""), True


def dedupe_csv(
    input_path: str,
    output_path: str,
    key_columns: list[str] | None = None,
    encoding: str = "utf-8",
) -> int:
    """Write the header and first row for each distinct key; return rows kept."""
    if _same_file(input_path, output_path):
        raise ValueError("input and output must be different files")
    if key_columns is not None and (not key_columns or any(not name for name in key_columns)):
        raise ValueError("key columns must contain non-empty names")

    source, close_source = _open_input(input_path, encoding)
    try:
        reader = csv.reader(source, strict=True)
        try:
            header = next(reader)
        except StopIteration as exc:
            raise ValueError("input CSV is empty; a header row is required") from exc

        if key_columns is None:
            indexes = None
        else:
            indexes = []
            for name in key_columns:
                matches = [index for index, column in enumerate(header) if column == name]
                if not matches:
                    raise ValueError(f"key column not found in header: {name!r}")
                if len(matches) > 1:
                    raise ValueError(f"key column name is ambiguous in header: {name!r}")
                indexes.append(matches[0])

        target: TextIO
        close_target: bool
        if output_path == "-":
            target, close_target = sys.stdout, False
        else:
            target, close_target = open(output_path, "w", encoding=encoding, newline=""), True

        try:
            writer = csv.writer(target, lineterminator="\r\n")
            writer.writerow(header)
            seen: set[tuple[str, ...]] = set()
            kept = 0
            for row in reader:
                if len(row) != len(header):
                    raise ValueError(
                        f"row ending at line {reader.line_num} has {len(row)} fields; "
                        f"expected {len(header)}"
                    )
                key = tuple(row) if indexes is None else tuple(row[index] for index in indexes)
                if key in seen:
                    continue
                seen.add(key)
                writer.writerow(row)
                kept += 1
            return kept
        finally:
            if close_target:
                target.close()
    finally:
        if close_source:
            source.close()


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Remove duplicate rows from a CSV file.")
    parser.add_argument("--input", required=True, metavar="INPUT.csv")
    parser.add_argument("--output", required=True, metavar="OUTPUT.csv")
    parser.add_argument("--keys", metavar="COLUMN[,COLUMN...]")
    parser.add_argument("--encoding", default="utf-8", metavar="ENCODING")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    keys = None
    if args.keys is not None:
        keys = args.keys.split(",")
        if any(not key for key in keys):
            parser.error("--keys must be a comma-separated list of non-empty column names")

    try:
        kept = dedupe_csv(args.input, args.output, keys, args.encoding)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        parser.error(str(exc))

    removed = _count_removed(args.input, args.output, args.encoding, kept)
    message = f"kept {kept} row{'s' if kept != 1 else ''}; removed {removed} duplicate{'s' if removed != 1 else ''}"
    print(message, file=sys.stderr if args.output == "-" else sys.stdout)
    return 0


def _count_removed(input_path: str, output_path: str, encoding: str, kept: int) -> int:
    """Count source records for the completion message."""
    source, close_source = _open_input(input_path, encoding)
    try:
        total = sum(1 for _ in csv.reader(source, strict=True)) - 1
        return total - kept
    finally:
        if close_source:
            source.close()


if __name__ == "__main__":
    raise SystemExit(main())
