import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import models


def write_model(folder):
    folder.mkdir(parents=True)
    for name in ("model.bin", "config.json", "tokenizer.json", "vocabulary.txt"):
        (folder / name).write_bytes(b"test")


class ModelCacheTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.addCleanup(patch.stopall)
        patch.object(models, "APP_DIR", self.root / "tg_chat_parser").start()
        self.lookup = Mock(return_value=None)
        patch.dict(sys.modules, {"huggingface_hub": SimpleNamespace(try_to_load_from_cache=self.lookup)}).start()

    def test_model_from_neighbor_never_queries_hub(self):
        folder = self.root / "mp3_transcriber_ru" / "models" / "whisper" / "medium"
        write_model(folder)
        self.assertEqual(models.model_path("medium"), folder)
        self.assertEqual(models.model_path("medium", offline=True), folder)
        self.lookup.assert_not_called()

    def test_partial_cache_is_not_used_offline(self):
        folder = self.root / "snapshot"
        write_model(folder)
        self.lookup.return_value = str(folder / "model.bin")
        self.assertEqual(models.model_path("base", offline=True), folder)

        (folder / "tokenizer.json").unlink()
        with self.assertRaises(FileNotFoundError):
            models.model_path("base", offline=True)
