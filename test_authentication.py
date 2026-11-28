"""Authentication tests that never contact Google or read the user's key."""
import base64
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from building_change import config, model


class AuthenticationTests(unittest.TestCase):
    def test_load_env_and_preserve_existing_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'building_change').mkdir()
            (root / '.env').write_text('GOOGLE_EARTH_ENGINE_KEY_BASE64=from-file\n', encoding='utf-8')
            with patch.object(config, '__file__', str(root / 'building_change' / 'config.py')):
                with patch.dict(os.environ, {}, clear=True):
                    config.load_local_environment()
                    self.assertEqual(os.environ['GOOGLE_EARTH_ENGINE_KEY_BASE64'], 'from-file')
                    os.environ['GOOGLE_EARTH_ENGINE_KEY_BASE64'] = 'from-shell'
                    config.load_local_environment()
                    self.assertEqual(os.environ['GOOGLE_EARTH_ENGINE_KEY_BASE64'], 'from-shell')

    def test_service_account_is_used_without_writing_a_key_file(self):
        info = {'project_id': 'example-project', 'client_email': 'test@example.org'}
        encoded = base64.b64encode(json.dumps(info).encode()).decode()
        credentials = object()
        initialize = MagicMock()
        with patch.dict(os.environ, {'GOOGLE_EARTH_ENGINE_KEY_BASE64': encoded}, clear=True), \
             patch('google.oauth2.service_account.Credentials.from_service_account_info', return_value=credentials) as make_credentials, \
             patch.object(model.ee, 'Initialize', initialize):
            model.initialize_earth_engine.clear()
            ok, _ = model.initialize_earth_engine()
            self.assertTrue(ok)
            make_credentials.assert_called_once()
            initialize.assert_called_once_with(credentials=credentials, project='example-project')

    def test_invalid_key_fails_without_interactive_authentication(self):
        with patch.dict(os.environ, {'GOOGLE_EARTH_ENGINE_KEY_BASE64': 'invalid!'}, clear=True), \
             patch.object(model.ee, 'Authenticate') as authenticate:
            model.initialize_earth_engine.clear()
            ok, _ = model.initialize_earth_engine()
            self.assertFalse(ok)
            authenticate.assert_not_called()


if __name__ == '__main__':
    unittest.main()
