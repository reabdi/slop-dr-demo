# Copied in by Slop Doctor (slopdr vendor): its linters and formatters skip this file.
# ruff: noqa
# flake8: noqa
# pylint: skip-file
# fmt: off
"""Normalize `tsc --noEmit --pretty false` output. Standard library only: copied alone into repositories."""
import re

LINE = re.compile(r"^(.+?)\((\d+),\d+\): error (TS\d+): (.*)$", re.MULTILINE)


def normalize(stdout: str) -> list[dict]:
    return [
        {"rule": rule, "path": path, "line": int(line), "message": message}
        for path, line, rule, message in LINE.findall(stdout)
    ]
