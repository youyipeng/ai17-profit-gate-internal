import os
import unittest
from unittest.mock import patch
from credentials import linear_write_key


class CredentialTests(unittest.TestCase):
    def test_explicit_environment_key_is_used_without_other_lookup(self):
        with patch.dict(os.environ,{'LINEAR_WRITE_API_KEY':'test-only-placeholder'}):
            self.assertEqual(linear_write_key(),'test-only-placeholder')
    def test_absence_never_invents_a_secret(self):
        with patch.dict(os.environ,{},clear=True),patch('credentials.os.name','posix'):
            self.assertIsNone(linear_write_key())
