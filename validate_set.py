#!/usr/bin/env python3
"""Draft offline checker for a locally unpacked, trusted-to-open directory.
Not an archive extractor, network client or replacement for app-side validation.
"""
import json
import re
import sys
import uuid
from pathlib import Path

try:
    from jsonschema import Draft202012Validator
except ImportError:
    sys.exit("Install jsonschema for structural validation.")

SCHEMA_PATH = Path(__file__).with_name("set.schema.json")
MAX_MANIFEST = 5 * 1024 * 1024
MAX_IMAGE = 5 * 1024 * 1024
MAX_TOTAL = 250 * 1024 * 1024
MAX_PIXELS = 25_000_000


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path):
    def invalid_constant(value):
        raise ValueError(f"Invalid JSON constant: {value}")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object,
                      parse_constant=invalid_constant)


def validate(folder):
    errors = []
    root = folder.resolve()
    manifest = root / "set.json"
    if manifest.is_symlink() or not manifest.is_file():
        return ["Missing or unsafe set.json"]
    if manifest.stat().st_size > MAX_MANIFEST:
        return ["Manifest exceeds prototype size limit"]
    try:
        schema = read_json(SCHEMA_PATH)
        Draft202012Validator.check_schema(schema)
        data = read_json(manifest)
    except (OSError, UnicodeError, ValueError, RecursionError) as error:
        return [f"Invalid JSON: {error}"]

    # The schema validates optional image credit as nonblank text; Markdown
    # and links are untrusted content rendered by the app, not executed here.
    validator = Draft202012Validator(schema)
    for issue in validator.iter_errors(data):
        where = "/".join(map(str, issue.absolute_path)) or "<root>"
        errors.append(f"{where}: {issue.message}")
    if errors:
        return errors

    try:
        if str(uuid.UUID(data["id"])) != data["id"]:
            errors.append("Set UUID must be canonical lower-case")
    except ValueError:
        errors.append("Set ID is not a UUID")

    cats = [c["id"] for c in data.get("categories", [])]
    ids = [c["id"] for c in data["cards"]]
    if len(set(cats)) != len(cats):
        errors.append("Duplicate category ID")
    if len(set(ids)) != len(ids):
        errors.append("Duplicate card ID")
    categories = set(cats)
    assets = set()
    for card in data["cards"]:
        if "category" in card and card["category"] not in categories:
            errors.append(f"{card['id']}: unknown category {card['category']}")
        for side in ("front", "back"):
            for block in card.get(side, []):
                if block["type"] == "image":
                    assets.add(block["path"])

    total = 0
    for relative in sorted(assets):
        parts = Path(relative).parts
        path = root / relative
        if path.resolve().is_relative_to(root) is False:
            errors.append(f"{relative}: path escapes package")
            continue
        if any((root.joinpath(*parts[:i])).is_symlink()
               for i in range(1, len(parts) + 1)):
            errors.append(f"{relative}: symlinks are not permitted")
            continue
        if not path.is_file():
            errors.append(f"{relative}: missing image")
            continue
        size = path.stat().st_size
        total += size
        if size > MAX_IMAGE:
            errors.append(f"{relative}: exceeds per-image limit")
            continue
        if total > MAX_TOTAL:
            errors.append(f"{relative}: total referenced assets exceed prototype size limit")
            break
        try:
            from PIL import Image
        except ImportError:
            errors.append("Install Pillow to verify image dimensions and decode.")
            break
        try:
            with Image.open(path) as image:
                expected = "PNG" if path.suffix == ".png" else "JPEG"
                if image.format != expected:
                    raise ValueError(f"Expected {expected}; found {image.format}")
                if image.width * image.height > MAX_PIXELS:
                    raise ValueError("Image exceeds pixel limit")
                image.verify()
            with Image.open(path) as image:
                image.load()
        except Exception as error:
            errors.append(f"{relative}: invalid image: {error}")

    return errors


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 validate_set.py <unpacked-set-directory>")
    result = validate(Path(sys.argv[1]))
    if result:
        print("Invalid set:\n" + "\n".join(f"- {error}" for error in result))
        sys.exit(1)
    print("Valid set")
