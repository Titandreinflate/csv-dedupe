"""Remove duplicate records from a headered CSV file."""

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


