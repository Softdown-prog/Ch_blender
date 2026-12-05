import copy
import unittest

from studio import fingerprint, load_studio, validate


class StudioTest(unittest.TestCase):
    def test_candidate(self):
        config = load_studio()
        self.assertEqual(config["status"], "unapproved")
        self.assertEqual(config["render"]["device"], "CPU")
        self.assertFalse(config["render"]["denoising"])
        self.assertEqual(len(config["lights"]), 3)

    def test_fingerprint(self):
        config = load_studio()
        self.assertEqual(fingerprint(config), fingerprint(dict(reversed(list(config.items())))))
        changed = copy.deepcopy(config)
        changed["lights"][0]["energy"] += 1
        self.assertNotEqual(fingerprint(config), fingerprint(changed))

    def test_invalid_render(self):
        for key, value in [("device", "GPU"), ("samples", 0), ("samples", True), ("seed", -1), ("gamma", float("nan"))]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                config = load_studio()
                config["render"][key] = value
                validate(config)

    def test_invalid_lights_and_materials(self):
        for key, value in [("energy", -1), ("location", [0, 0, 0]), ("color", [1, 2, 1]), ("size", 0)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                config = load_studio()
                config["lights"][0][key] = value
                validate(config)
        config = load_studio()
        config["materials"]["stone"]["roughness"] = 2
        with self.assertRaises(ValueError):
            validate(config)


if __name__ == "__main__":
    unittest.main()
