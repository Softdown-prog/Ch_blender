"""Synthetic checkpoint tests: no Blender or network."""
import tempfile
import unittest
from pathlib import Path
from PIL import Image

from frame_cache import Checkpoint, fingerprint, export_checkpoint, load_checkpoint, NAMES


class FrameCacheTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / "output"
        self.cache = self.root / "cache"
        self.out.mkdir()
        (self.out / "frames").mkdir()
        self.key = "a" * 64
        self.first = NAMES[0]
        self.cp = Checkpoint(self.out, self.cache, self.key, 64)

    def png(self, name, color=(255,0,0,255)):
        im = Image.new("RGBA", (64, 64))
        im.putpixel((15,15), color)
        im.save(self.out / "frames" / name)

    def saved(self):
        self.png(self.first)
        self.cp.record(self.first)
        self.assertEqual(export_checkpoint(self.out, self.cache, self.key), 1)
        (self.out / "frames" / self.first).unlink()

    def test_resume_one_valid_frame(self):
        self.saved()
        cp = Checkpoint(self.out, self.cache, self.key, 64)
        self.assertTrue(cp.restore(self.first))
        self.assertEqual(cp.reused, 1)
        self.assertEqual(load_checkpoint(self.out, self.key), cp.hashes)

    def test_wrong_key_never_restored(self):
        self.saved()
        self.assertFalse(Checkpoint(self.out, self.cache, "b"*64, 64).restore(self.first))

    def test_corrupt_frame_not_restored(self):
        self.saved()
        (self.cache / "frames" / self.first).write_bytes(b"corrupt")
        self.assertFalse(Checkpoint(self.out, self.cache, self.key, 64).restore(self.first))

    def test_partial_write_without_checkpoint_not_exported(self):
        self.png(self.first)
        self.cp.record(self.first)
        self.png(NAMES[1])
        self.assertEqual(export_checkpoint(self.out, self.cache, self.key), 1)
        self.assertFalse((self.cache / "frames" / NAMES[1]).exists())

    def test_invalid_png_not_recorded(self):
        (self.out / "frames" / self.first).write_bytes(b"invalid")
        with self.assertRaises(OSError):
            self.cp.record(self.first)
        self.assertFalse((self.out / "checkpoint.json").exists())

    def test_empty_frame_not_recorded(self):
        Image.new("RGBA", (64, 64)).save(self.out / "frames" / self.first)
        with self.assertRaisesRegex(ValueError, "Empty"):
            self.cp.record(self.first)

    def test_fingerprint_changes_with_recipe_image_kit_cpu(self):
        src = self.root / "src"
        src.mkdir()
        recipe = src / "recipe.json"
        recipe.write_text("v1")
        image = "image@sha256:"+"a"*64
        kit = "b"*40
        base = fingerprint(src, image, kit, {"cpu":"one"})
        self.assertEqual(base, fingerprint(src, image, kit, {"cpu":"one"}))
        self.assertNotEqual(base, fingerprint(src, image, kit, {"cpu":"two"}))
        self.assertNotEqual(base, fingerprint(src, image, "c"*40, {"cpu":"one"}))
        self.assertNotEqual(base, fingerprint(src, "image@sha256:"+"b"*64, kit, {"cpu":"one"}))
        recipe.write_text("v2")
        self.assertNotEqual(base, fingerprint(src, image, kit, {"cpu":"one"}))

    def test_cache_with_all_24_frames(self):
        for name in NAMES:
            self.png(name)
            self.cp.record(name)
        self.assertEqual(export_checkpoint(self.out, self.cache, self.key), 24)
        for name in NAMES:
            (self.out / "frames" / name).unlink()
        cp = Checkpoint(self.out, self.cache, self.key, 64)
        self.assertTrue(all(cp.restore(name) for name in NAMES))
        self.assertEqual(cp.reused, 24)


if __name__ == "__main__":
    unittest.main()
