"""Regression tests for optional image attribution in the draft v1 format."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from validate_set import validate
from validate_catalog import validate as validate_catalog


CREDIT = (
    "Photo: Example photographer. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). "
    "[Source](https://example.com/photo). Cropped and resized."
)


class ImageCreditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "sets" / "visual"
        (self.folder / "assets").mkdir(parents=True)
        Image.new("RGB", (12, 18), "blue").save(self.folder / "assets" / "photo.jpg")
        self.image = {"type": "image", "path": "assets/photo.jpg", "alt": "A blue rectangle."}
        self.data = {
            "schemaVersion": 1, "id": "a3ec8912-ee75-4a78-9377-b142b99c3d7b",
            "contentVersion": 1, "title": "Image credit test",
            "cards": [{"id": "shape", "title": "Shape", "assessable": True,
                       "front": [self.image], "back": [{"type": "text", "text": "Rectangle."}]}],
        }

    def check(self, valid=True):
        (self.folder / "set.json").write_text(json.dumps(self.data), encoding="utf-8")
        errors = validate(self.folder)
        if valid:
            self.assertEqual(errors, [])
        else:
            self.assertTrue(errors, "Invalid set accepted")

    def test_existing_image_without_credit_remains_valid(self):
        self.check()

    def test_markdown_credit_on_front(self):
        self.image["credit"] = CREDIT
        self.check()

    def test_credits_on_both_faces(self):
        self.image["credit"] = CREDIT
        back_image = copy.deepcopy(self.image)
        back_image["credit"] = "Illustration by the author. Original artwork."
        self.data["cards"][0]["back"].append(back_image)
        self.check()

    def test_multiple_images_can_have_independent_credits(self):
        self.image["credit"] = CREDIT
        self.data["cards"][0]["front"].append(
            dict(self.image, credit="Public domain. [Source](https://example.com/photo).")
        )
        self.check()

    def test_invalid_credit_values(self):
        for value in (None, 3, True, {}, [], "", " \t\n"):
            with self.subTest(value=value):
                self.image["credit"] = value
                self.check(valid=False)

    def test_credit_does_not_replace_alt(self):
        self.image["credit"] = CREDIT
        self.image.pop("alt")
        self.check(valid=False)

    def test_credit_is_not_a_text_block_property(self):
        self.data["cards"][0]["back"][0]["credit"] = CREDIT
        self.check(valid=False)

    def test_unknown_image_field_still_rejected(self):
        self.image["credit"] = CREDIT
        self.image["unknown"] = "unsupported"
        self.check(valid=False)

    def test_catalog_accepts_credit_and_rejects_invalid_credit(self):
        catalog = {
            "schemaVersion": 1, "title": "Test catalog",
            "sets": [{"id": self.data["id"], "title": self.data["title"],
                      "path": "sets/visual/set.json", "cardCount": 1}],
        }
        (self.root / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
        self.image["credit"] = CREDIT
        self.check()
        self.assertEqual(validate_catalog(self.root), [])
        self.image["credit"] = None
        self.check(valid=False)
        self.assertTrue(validate_catalog(self.root))


if __name__ == "__main__":
    unittest.main()
