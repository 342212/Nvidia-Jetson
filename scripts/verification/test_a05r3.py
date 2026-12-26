"""The identification registers must preserve uncertainty even without vendor files."""
import json
import unittest

import validate_a05r3 as audit


class IdentityTests(unittest.TestCase):
    def setUp(self):
        self.rows = audit.register('engineering/architecture/MODULE_IDENTITY_MATRIX.csv', 'record_id')
        self.notices = audit.register('engineering/requirements/PRODUCT_CHANGE_NOTICES.csv', 'notice_id')
        self.evidence = json.loads((audit.ROOT/'validation/A05R3_identification.json').read_text())
        self.sources = self.evidence['offline_identifier_matches']
        self.gpio = ' '.join('p3737-0000+'+v.lower() for v in self.sources['GPIO'])
        self.releases = [{} for _ in range(12)]
        self.releases[1] = dict(title='JetPack 7.2.1',
                                releaseNotes=dict(releaseNotesTooltip='PCN211461 and PCN211462'))
        self.releases[11] = dict(title='JetPack 5.1.7',
                                 releaseNotes=dict(releaseNotesTooltip='PCN 214041'))

    def test_registers(self):
        self.assertEqual(audit.check_identity(self.rows, self.sources.keys(), self.gpio),
                         self.evidence['software_board_skus'])
        self.assertEqual(audit.check_notices(self.notices, self.releases),
                         self.evidence['release_index_mentions'])

    def test_identity_mutations(self):
        for row, field, new in [('TARGET', 'assembly_identifier', 'P3701-0005'),
                                ('TARGET', 'hardware_fab', 'REV-A'),
                                ('TARGET', 'alternative_ordering_numbers', audit.CODES[0]),
                                ('B0004', 'board_sku', '4'),
                                ('B0005', 'memory', '64 GB LPDDR5'),
                                ('B0008', 'source_ids', 'MISSING')]:
            with self.subTest(row=row, field=field):
                altered = dict(self.rows)
                altered[row] = {**self.rows[row], field: new}
                with self.assertRaises(ValueError):
                    audit.check_identity(altered, self.sources.keys(), self.gpio)

    def test_release_mention_is_not_effectivity(self):
        self.notices['PCN214041']['effective_date'] = '2026-01-01'
        with self.assertRaisesRegex(ValueError, 'effective_date'):
            audit.check_notices(self.notices, self.releases)

    def test_missing_owner_lead(self):
        del self.notices['PCN210341']
        with self.assertRaisesRegex(ValueError, 'inventory'):
            audit.check_notices(self.notices, self.releases)
