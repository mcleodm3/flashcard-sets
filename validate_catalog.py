#!/usr/bin/env python3
"""Draft offline checker for an unpacked publisher directory.

Not a network client, archive extractor or replacement for Swift validation.
"""
import json
import sys
from pathlib import Path

from validate_set import (
    Draft202012Validator, MAX_MANIFEST, unique_object, validate as validate_set,
)

SCHEMA = Path(__file__).with_name("catalog.schema.json")
MAX_DEPTH = 64


def bounded_json(path):
    if path.stat().st_size > MAX_MANIFEST:
        raise ValueError("JSON exceeds prototype size limit")
    source = path.read_text(encoding="utf-8")
    depth = 0
    in_string = escaped = False
    for char in source:
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char in "[{":
            depth += 1
            if depth > MAX_DEPTH:
                raise ValueError("JSON nesting exceeds 64 levels")
        elif char in "]}":
            depth -= 1

    def invalid_constant(value):
        raise ValueError(f"Invalid JSON constant: {value}")

    return json.loads(source, object_pairs_hook=unique_object,
                      parse_constant=invalid_constant)


def unsafe_path(root, relative):
    parts = Path(relative).parts
    path = root / relative
    return (not path.resolve().is_relative_to(root)
            or any(root.joinpath(*parts[:i]).is_symlink()
                   for i in range(1, len(parts) + 1)))


def validate(folder):
    root = folder.resolve()
    if (root / "set.json").exists() or (root / "set.json").is_symlink():
        return ["Publisher root must not also contain set.json"]
    catalog = root / "catalog.json"
    if catalog.is_symlink() or not catalog.is_file():
        return ["Missing or unsafe catalog.json"]
    try:
        schema = bounded_json(SCHEMA)
        Draft202012Validator.check_schema(schema)
        data = bounded_json(catalog)
    except (OSError, UnicodeError, ValueError, RecursionError) as error:
        return [f"Invalid JSON: {error}"]
    errors = [
        f"{'/'.join(map(str, issue.absolute_path)) or '<root>'}: {issue.message}"
        for issue in Draft202012Validator(schema).iter_errors(data)
    ]
    if errors:
        return errors

    ids, paths = set(), set()
    for entry in data["sets"]:
        relative = entry["path"]
        if entry["id"] in ids:
            errors.append(f"{relative}: duplicate catalog set ID")
        if relative in paths:
            errors.append(f"{relative}: duplicate catalog path")
        ids.add(entry["id"])
        paths.add(relative)
        try:
            manifest = root / relative
            if unsafe_path(root, relative) or not manifest.is_file():
                errors.append(f"{relative}: missing or unsafe manifest")
                continue
            content = bounded_json(manifest)
            issues = validate_set(manifest.parent)
            if issues:
                errors.extend(f"{relative}: {issue}" for issue in issues)
                continue
            if content["id"] != entry["id"]:
                errors.append(f"{relative}: catalog ID differs from set ID")
            if content["title"] != entry["title"]:
                errors.append(f"{relative}: catalog title differs from set title")
            if "description" in entry and entry["description"] != content.get("description"):
                errors.append(f"{relative}: catalog description differs from set description")
            if "cardCount" in entry and entry["cardCount"] != len(content["cards"]):
                errors.append(f"{relative}: catalog card count differs from set card count")
        except (OSError, UnicodeError, ValueError, RecursionError, RuntimeError) as error:
            errors.append(f"{relative}: {error}")
    return errors


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 validate_catalog.py <unpacked-publisher-directory>")
    result = validate(Path(sys.argv[1]))
    if result:
        print("Invalid catalog:\n" + "\n".join(f"- {error}" for error in result))
        sys.exit(1)
    print("Valid catalog")
