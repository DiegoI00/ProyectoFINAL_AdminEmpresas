import os
import unittest
from unittest.mock import patch
import launcher
import copilot

class LauncherTests(unittest.TestCase):
    def test_supported_python_minor(self):
        with patch('launcher.sys.version_info', (3, 13, 17)):
            self.assertFalse(any('Python 3.13.x' in issue for issue in launcher.dependency_issues()))

    def test_unsupported_python_minor(self):
        for version in ((3, 12, 0), (3, 15, 0)):
            with self.subTest(version=version), patch('launcher.sys.version_info', version):
                self.assertTrue(any('Python 3.13.x' in issue for issue in launcher.dependency_issues()))

    def test_model_tags(self):
        self.assertEqual(launcher.missing_models({'qwen3:8b', 'nomic-embed-text'}), [])
        self.assertEqual(launcher.missing_models({'qwen3:8b'}), ['nomic-embed-text:latest'])

    @patch('launcher.request_json', return_value=(200, {'models': [{'name':'qwen3:8b'}]}))
    def test_api_tags(self, mock):
        self.assertEqual(launcher.ollama_models(), {'qwen3:8b'})

    @patch('launcher.request_json', return_value=(404, None))
    def test_unpublished_webhook(self, mock):
        self.assertFalse(launcher.probe_webhook())

    @patch('launcher.request_json', return_value=(200, {'message': {'content':'OK'}}))
    def test_published_webhook(self, mock):
        self.assertTrue(launcher.probe_webhook())
        self.assertEqual(mock.call_args.args[0], launcher.WEBHOOK)

    @patch('launcher.spawn_service')
    @patch('launcher.probe_webhook', return_value=True)
    @patch('launcher.n8n_ready', return_value=True)
    @patch('launcher.ollama_models', return_value=set(launcher.MODELS))
    def test_reuse_services(self, models, ready, probe, spawn):
        self.assertTrue(launcher.prepare_ai())
        spawn.assert_not_called()

    @patch('copilot.embedding', side_effect=AssertionError('No model call expected'))
    @patch('copilot.model_chat', side_effect=AssertionError('No model call expected'))
    def test_basic_is_offline(self, model, embedding):
        with patch.dict(os.environ, {'DGD_LOCAL_ONLY':'1'}):
            answer = copilot.chat('¿Cómo cambio el nombre de una versión?')
        self.assertFalse(answer['generative'])
        self.assertEqual(answer['retrieval'], 'léxica')
        model.assert_not_called()
        embedding.assert_not_called()
