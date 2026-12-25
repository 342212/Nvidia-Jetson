"""Offline regression tests using the A05 catalog and controlled mutations."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

import validate_sources as v


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.tables = v.read_tables(v.ROOT)
        self.rows = self.tables[v.CAT]
        self.source = self.rows[0]

    def rejects(self, fragment):
        result = v.validate(self.tables)
        self.assertFalse(result['metadata_valid'])
        self.assertIn(fragment, ' '.join(result['errors']))

    def test_valid_offline(self):
        with patch.object(v, 'urlopen', side_effect=AssertionError):
            result = v.validate(self.tables)
        self.assertTrue(result['metadata_valid'], result['errors'])
        self.assertEqual(26, sum(result['requirements'].values()))
        self.assertIn('EXTERNAL_NOT_CHECKED', result['file_checks'].values())

    def test_header(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / v.CAT
            path.parent.mkdir(parents=True)
            path.write_text('source_id,title\n')
            with self.assertRaisesRegex(ValueError, 'header'):
                v.read_tables(Path(directory))

    def test_duplicate_id(self):
        self.rows.append(self.source.copy())
        self.rejects('duplicate source ID')

    def test_duplicate_revision(self):
        self.rows.append(dict(self.source, source_id='ANOTHER'))
        self.rejects('duplicate document')

    def test_bad_fields(self):
        for key, value, message in [
            ('verification_status', 'DONE', 'contradictory'),
            ('access_status', 'NETWORK_BLOCKED', 'contradictory'),
            ('revision', '', 'revision'), ('revision', 'UNKNOWN', 'revision'),
            ('sha256', '0' * 63, 'SHA-256'), ('file_size_bytes', '-1', 'size'),
            ('module_variant', '', 'module_variant'), ('hardware_revision', '', 'hardware_revision'),
            ('bsp_release', '', 'bsp_release'), ('retrieval_date', 'bad', 'date'),
            ('landing_url', 'https://', 'URL'), ('download_url', 'https://user@host.org/', 'URL')
        ]:
            with self.subTest(key=key, value=value):
                old = self.source[key]
                self.source[key] = value
                self.rejects(message)
                self.source[key] = old

    def test_blocked_with_hash(self):
        next(r for r in self.rows if r['access_status'] == 'NETWORK_BLOCKED')['sha256'] = 'a' * 64
        self.rejects('unacquired')

    def test_missing_source(self):
        self.tables[v.COV][0]['source_id'] = 'NO-SOURCE'
        self.rejects('missing from catalog')

    def test_wrong_risk(self):
        self.tables[v.MAP][0]['risk_id'] = 'R99'
        self.rejects('risk missing')

    def test_incomplete_coverage(self):
        self.tables[v.COV].pop(0)
        self.rejects('incomplete SRC')

    def test_missing_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            result = v.validate(self.tables, Path(directory))
        self.assertFalse(result['metadata_valid'])
        self.assertIn('FileNotFoundError', result['file_checks']['TB'])

    def test_login_not_pdf(self):
        data = b'<html>Sign in</html>'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'TB.pdf'
            path.write_bytes(data)
            self.assertIn('mismatch', v.file_check(path, self.source))
            row = dict(self.source, sha256=hashlib.sha256(data).hexdigest(), file_size_bytes=str(len(data)))
            self.assertEqual('unexpected HTML', v.file_check(path, row))

    def test_access_is_independent(self):
        url = 'https://example.org/'
        for exc, expected in [(HTTPError(url, 401, '', {}, None), 'AUTHENTICATION_REQUIRED'),
                              (URLError('Tunnel connection failed: 403 Forbidden'), 'NETWORK_BLOCKED'),
                              (HTTPError(url, 403, '', {}, None), 'ACCESS_DENIED_403')]:
            with patch.object(v, 'urlopen', side_effect=exc):
                self.assertEqual(expected, v.probe(url))
        response = MagicMock(status=200, url=url)
        response.__enter__.return_value = response
        with patch.object(v, 'urlopen', return_value=response):
            response.read.return_value = b'<input type="password">'
            self.assertEqual('AUTHENTICATION_REQUIRED', v.probe(url))
            response.read.return_value = b'<html>Landing page</html>'
            self.assertEqual('REACHABLE_200', v.probe(url))


if __name__ == '__main__':
    unittest.main()
