"""Mutation tests on metadata only. No vendor files or network required."""
import json
import unittest

import validate_a05r2 as audit
import validate_sources as base


class IntegrationChecks(unittest.TestCase):
    def setUp(self):
        self.tables = base.read_tables(base.ROOT)
        self.rows = audit.derived()
        self.evidence = json.loads((base.ROOT/'validation/A05R2_validation.json').read_text())
        self.sources = {r['source_id']: r for r in self.tables[base.CAT]}

    def inventory(self):
        audit.check_inventory(self.evidence['embedded'], self.evidence['worksheets'], self.sources)

    def test_snapshot(self):
        self.inventory()
        for name, result in audit.run().items():
            if name not in ('file_checks', 'external_files_checked'):
                self.assertEqual(result, self.evidence[name])
        self.assertTrue(all(v == 'MATCH' for v in self.evidence['file_checks'].values()))

    def test_duplicate_bytes(self):
        self.sources['DG']['sha256'] = self.sources['DS']['sha256']
        self.assertIn('duplicate file', str(base.validate(self.tables)['errors']))

    def test_attachments(self):
        del self.evidence['embedded']['PIN']
        with self.assertRaisesRegex(ValueError, 'embedded inventory'):
            self.inventory()

    def test_wrong_parent(self):
        self.evidence['embedded']['SCH']['parent'] = 'DS'
        with self.assertRaisesRegex(ValueError, 'SCH'):
            self.inventory()

    def test_sheet_visibility(self):
        self.evidence['worksheets']['Jetson_AGX_Orin']['visibility'] = 'hidden'
        with self.assertRaisesRegex(ValueError, 'worksheets'):
            self.inventory()

    def test_required_source_field(self):
        self.sources['MUX']['publisher'] = ''
        self.assertIn('missing publisher', str(base.validate(self.tables)['errors']))

    def test_unit(self):
        self.rows['ELECTRICAL_LIMITS'][0]['unit'] = 'mm'
        with self.assertRaisesRegex(ValueError, 'unit'):
            audit.check_records(self.tables, self.rows)

    def test_revision(self):
        self.rows['DESIGN_RULE_SOURCES'][0]['revision'] = '1.0'
        with self.assertRaisesRegex(ValueError, 'revision'):
            audit.check_records(self.tables, self.rows)

    def test_reserved(self):
        item = next(x for x in self.rows['PINMUX_DISCREPANCIES'] if x['contact'] == 'L41')
        item['status'] = 'APPROVED'
        with self.assertRaisesRegex(ValueError, 'L41'):
            audit.check_records(self.tables, self.rows)

    def test_missing_variant(self):
        self.rows['ELECTRICAL_LIMITS'][0]['applicable_variant'] = ''
        with self.assertRaisesRegex(ValueError, 'applicable_variant'):
            audit.check_records(self.tables, self.rows)
