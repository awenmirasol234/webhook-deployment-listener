import json
import tempfile
import unittest
from pathlib import Path
from src.webhook_config import load_webhooks


class WebhookConfigTests(unittest.TestCase):
    def write_config(self, definitions):
        temporary_file = tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            suffix=".json",
            delete=False,
        )
        self.addCleanup(Path(temporary_file.name).unlink, missing_ok=True)

        with temporary_file:
            json.dump(definitions, temporary_file)

        return temporary_file.name

    def test_loads_valid_webhook_definitions(self):
        config_path = self.write_config(
            {
                "/rms": {
                    "secret": "secret",
                    "script": "/deploy.py",
                }
            }
        )

        self.assertEqual(
            load_webhooks(config_path),
            {"/rms": {"secret": "secret", "script": "/deploy.py"}},
        )

    def test_accepts_empty_configuration(self):
        config_path = self.write_config({})

        self.assertEqual(load_webhooks(config_path), {})

    def test_rejects_non_object_configuration(self):
        config_path = self.write_config([])

        with self.assertRaisesRegex(ValueError, "must be a JSON object"):
            load_webhooks(config_path)

    def test_rejects_route_without_leading_slash(self):
        config_path = self.write_config(
            {"rms": {"secret": "secret", "script": "/deploy.py"}}
        )

        with self.assertRaisesRegex(ValueError, "route must start"):
            load_webhooks(config_path)

    def test_rejects_non_object_webhook_definition(self):
        config_path = self.write_config({"/rms": "invalid"})

        with self.assertRaisesRegex(ValueError, "definition must be an object"):
            load_webhooks(config_path)

    def test_rejects_missing_secret(self):
        config_path = self.write_config({"/rms": {"script": "/deploy.py"}})

        with self.assertRaises(KeyError):
            load_webhooks(config_path)

    def test_rejects_empty_or_non_string_secret(self):
        for secret in ("", None, 123):
            with self.subTest(secret=secret):
                config_path = self.write_config(
                    {"/rms": {"secret": secret, "script": "/deploy.py"}}
                )

                with self.assertRaisesRegex(ValueError, "secret"):
                    load_webhooks(config_path)

    def test_rejects_missing_script(self):
        config_path = self.write_config({"/rms": {"secret": "secret"}})

        with self.assertRaises(KeyError):
            load_webhooks(config_path)

    def test_rejects_empty_or_non_string_script(self):
        for script in ("", None, 123):
            with self.subTest(script=script):
                config_path = self.write_config(
                    {"/rms": {"secret": "secret", "script": script}}
                )

                with self.assertRaisesRegex(ValueError, "script path"):
                    load_webhooks(config_path)

    def test_missing_configuration_file_raises_file_not_found(self):
        with tempfile.TemporaryDirectory() as directory:
            missing_path = Path(directory) / "missing-webhooks.json"

            with self.assertRaises(FileNotFoundError):
                load_webhooks(missing_path)

    def test_rejects_malformed_json(self):
        temporary_file = tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            suffix=".json",
            delete=False,
        )
        self.addCleanup(Path(temporary_file.name).unlink, missing_ok=True)

        with temporary_file:
            temporary_file.write("{")

        with self.assertRaises(json.JSONDecodeError):
            load_webhooks(temporary_file.name)


if __name__ == "__main__":
    unittest.main()
