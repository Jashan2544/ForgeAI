import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
import numpy as np
import local_ai
import forgeai

class SemanticTests(unittest.TestCase):
    def setUp(self):
        self.agent=dict(chunks=forgeai.ingest({"faq.txt":b"Paid leave lasts 20 days.\nTravel needs approval."}),
                        index=[[1,0],[0,1]],embedding="test",threshold=.65,k=1,tools={},model="",prompt="Use evidence.")

    def test_synonym(self):
        with patch("local_ai.api",return_value={"embeddings":[[3,0]]}):
            self.assertEqual(forgeai.answer(self.agent,"Vacation?")["refs"],["C1"])
            np.testing.assert_allclose(local_ai.vectors(["Vacation"],"test"),[[1,0]])

    def test_unrelated(self):
        with patch("local_ai.api",return_value={"embeddings":[[-1,0]]}):
            self.assertEqual(forgeai.answer(self.agent,"Telescopes?")["kind"],"refuse")

    def test_model_refusal(self):
        self.agent["model"]="test"
        with patch("local_ai.api",side_effect=[{"embeddings":[[1,0]]},{"message":{"content":"UNKNOWN"}}]):
            self.assertEqual(forgeai.answer(self.agent,"Vacation?")["kind"],"refuse")

    def test_missing_sku(self):
        with patch("local_ai.api",return_value={"embeddings":[[1,0]]}):
            self.assertEqual(forgeai.answer(self.agent,"Cost of AX404?")["kind"],"refuse")

    def test_bad_index(self):
        with patch("local_ai.api",return_value={"embeddings":[[0,0]]}):
            with self.assertRaises(ValueError):
                local_ai.vectors(["Question"],"test")

    def test_unavailable(self):
        with patch("local_ai.urlopen",side_effect=ConnectionError):
            self.assertEqual(local_ai.installed(),[])
            with self.assertRaises(RuntimeError):
                forgeai.answer(self.agent,"Vacation?")
