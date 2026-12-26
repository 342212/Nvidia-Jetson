"""Offline ORION-X64 source integration checks. Optional originals require PyMuPDF."""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import validate_sources as base

ROOT = base.ROOT
REQ = ROOT / 'engineering/requirements'
EMBEDDED = ('BRING', 'LAYOUT', 'PIN', 'SCH')
SHEETS = {
    'E2421_E2425_SLT_Pinmux_Config': ('hidden', 'A1:BH1138'),
    'Customer-Readme': ('visible', 'A10:G38'),
    'Jetson_AGX_Orin': ('visible', 'A1:BL1138'),
    'T234_Chip_Down_Pinmux_Template': ('hidden', 'A1:BI1138'),
}
DISPUTED = {'H6': 'RGMII_RD2', 'L6': 'GPIO02', 'L48': 'UART4_RX', 'L49': 'UART4_CTS', 'H48': 'RSVD'}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def records(path):
    with path.open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f, strict=True))
    check(rows and all(None not in r and None not in r.values() for r in rows), str(path))
    return rows


def derived():
    return {name: records(REQ / f'A05R2_{name}.csv') for name in
            ('ELECTRICAL_LIMITS', 'DESIGN_RULE_SOURCES', 'PINMUX_FIELDS', 'PINMUX_DISCREPANCIES')} | {
                'conflicts': records(ROOT / 'engineering/reviews/A05R2_CONFLICT_MATRIX.csv')}


def check_records(tables, rows):
    sources = {s['source_id']: s for s in tables[base.CAT]}
    limits = rows['ELECTRICAL_LIMITS']
    for group in rows.values():
        for r in group:
            for field, val in r.items():
                if field not in ('minimum', 'typical', 'maximum'):
                    check(val.strip(), f'empty {field}')
            if 'source_id' in r:
                source = sources[r['source_id']]
                check(source['revision'] == r.get('document_revision', r.get('revision')), 'revision')
    check(len({r['limit_id'] for r in limits}) == len(limits) == 77, 'limit inventory')
    check(set(EMBEDDED) | {'MUX', 'DS', 'DG', 'STEP'} <= sources.keys(), 'source inventory')
    for r in limits:
        check(r['unit'] in {'V', 'A', 'uA', '°C', 'W', '%RH', 'years', 'ms', 'mV', 'us', 'ns', 'V/ns', 'MHz'}, 'unit')
        check(any(r[f] for f in ('minimum', 'typical', 'maximum')), 'empty limits')
        check((r['class'] == 'ABSOLUTE') == (r['table_number'] == '7-1'), 'stress class')
        check((r['class'] == 'RECOMMENDED') == (r['table_number'] == '7-2'), 'operating class')
        if r['parameter'] == 'SYS_VIN_SV':
            check(r['applicable_variant'] == 'JAOi only', 'SV variant')
    check(len({r['rule_id'] for r in rows['DESIGN_RULE_SOURCES']}) == 30, 'design guide topics')
    pins = {r['contact']: r for r in rows['PINMUX_DISCREPANCIES']}
    check(len(pins) == len(rows['PINMUX_DISCREPANCIES']), 'duplicate discrepancy')
    for k, name in DISPUTED.items():
        check(pins[k]['module_label'] == name and pins[k]['status'] == 'SOURCE_RECONCILED', k)
    for k in ('L41', 'L42', 'L44', 'L45', 'L47', 'L59'):
        check(pins[k]['module_label'] == 'RSVD' and pins[k]['status'] == 'REVIEW_REQUIRED', k)
    previous = {r['requirement_id'] for r in records(REQ / 'document_conflicts.csv')}
    conflicts = {r['conflict_id']: r for r in rows['conflicts']}
    check(previous <= conflicts.keys() and len(conflicts) == len(rows['conflicts']), 'conflicts')
    for r in conflicts.values():
        for key in r['new_source'].split():
            check(key + ' ' + sources[key]['revision'] in r['document_revision'], 'conflict revision')
    return dict(Counter(conflicts[k]['resolution_status'] for k in previous))


def check_inventory(attachments, sheets, sources):
    check(set(attachments) == set(EMBEDDED), 'embedded inventory')
    for k, v in attachments.items():
        check(v['parent'] == 'DG' and v['sha256'] == sources[k]['sha256'], k)
    check({k: (v['visibility'], v['range']) for k, v in sheets.items()} == SHEETS, 'worksheets')


def workbook(blob):
    """OOXML only. Never instantiate an office application or evaluate formulas."""
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        check(z.testzip() is None, 'CRC')
        def tree(name):
            return ET.fromstring(z.read('xl/' + name))
        book = tree('workbook.xml')
        strings = [''.join(t.text or '' for t in s.findall('.//{*}t'))
                   for s in tree('sharedStrings.xml')]
        names = book.findall('.//{*}definedName')
        meta = {'defined_names': len(names), 'broken_names': sum('#REF!' in (n.text or '') for n in names),
                'vba': 'xl/vbaProject.bin' in z.namelist(),
                'external_relationships': sum(z.read(n).count(b'TargetMode="External"')
                                              for n in z.namelist() if n.endswith('.rels'))}
        links = {r.get('Id'): r.get('Target') for r in tree('_rels/workbook.xml.rels')}
        inventory, cells = {}, {}
        for sheet in book.findall('.//{*}sheet'):
            name = sheet.get('name')
            rid = next(v for k, v in sheet.attrib.items() if k.endswith('}id'))
            sh = tree(links[rid].removeprefix('/xl/'))
            fs = cache = errors = 0
            content = {}
            for c in sh.iterfind('.//{*}c'):
                v = c.findtext('{*}v')
                if c.find('{*}f') is not None:
                    fs += 1
                    cache += bool(v)
                elif v:
                    content[c.get('r')] = strings[int(v)] if c.get('t') == 's' else v
                errors += c.get('t') == 'e'
            inventory[name] = dict(visibility=sheet.get('state', 'visible'),
                                   range=sh.find('{*}dimension').get('ref'), formulas=fs,
                                   nonempty_formula_caches=cache, error_cells=errors)
            cells[name] = content
        return meta, inventory, cells


def inspect(files, sources, rows):
    import fitz

    expected = {'DS': 862936, 'DG': 3763814, 'MUX': 2333558, 'STEP': 850660}
    evidence = {'embedded': {}, 'pdf': {}, 'input_bytes': {}}
    for key, size in expected.items():
        path = files / (key + '.' + sources[key]['file_format'].lower())
        check(path.stat().st_size == size, key + ' differs from owner size')
        evidence['input_bytes'][key] = size
    for key, count in [('DG', 146), ('DS', 57)]:
        with fitz.open(files / (key+'.pdf')) as doc:
            names = doc.embfile_names()
            annotations = sum(a.type[0] == 17 for p in doc for a in p.annots())
            readable = sum(bool(p.get_text().strip()) for p in doc)
            check(len(doc) == readable == count and not annotations, key)
            check(len(names) == (4 if key == 'DG' else 0), 'embedded count')
            evidence['pdf'][key] = dict(pages_read=readable, file_annotations=annotations,
                                       name_tree_files=len(names), title=doc.metadata['title'])
            for n in names:
                raw = doc.embfile_get(n)
                matches = [k for k in EMBEDDED if sources[k]['notes'].startswith(n+'.')]
                check(len(matches) == 1, 'Unrecognized embedded filename')
                k = matches[0]
                _, tabs, content = workbook(raw)
                evidence['embedded'][k] = dict(parent=key, name=n, bytes=len(raw),
                                                sha256=hashlib.sha256(raw).hexdigest(), sheets=list(tabs))
                if k == 'PIN':
                    pins = content['Jetson_AGX_Orin_DG']
                    matrix = content['Jetson_AGX_Orin_Pin_Matrix']
    meta, tabs, cells = workbook((files / 'MUX.xlsm').read_bytes())
    check_inventory(evidence['embedded'], tabs, sources)
    evidence.update(workbook=meta, worksheets=tabs)
    check(float(cells['Customer-Readme']['C25']) == float(sources['MUX']['revision']), 'workbook revision')
    grid = {matrix[col+'1']+matrix[f'A{i}']: matrix[col+str(i)] for col in 'BCDEFGHIJKL'
            for i in range(2, 67) if col+str(i) in matrix}
    contacts = {pins[f'C{i}']: pins[f'D{i}'] for i in range(2, 701)}
    check(len(contacts) == 699 and contacts.keys() == grid.keys(), 'connector set')
    delta = sorted(k for k in grid if grid[k] != contacts[k])
    check(delta == ['A3', 'J62', 'L53', 'L63'], 'matrix differences')
    mux = cells['Jetson_AGX_Orin']
    mapped = {v: mux['B'+k[1:]] for k, v in mux.items()
              if re.fullmatch('A[0-9]+', k) and re.fullmatch('[A-HJKL][0-9]+', v)}
    mismatch = sorted(k for k in mapped if contacts[k] != mapped[k])
    check(len(mapped) == 389 and 'H48' not in mapped, 'MUX contact set')
    check(mux['A115'] == 'F51' and mux['BK115'] == 'H48', 'package namespace')
    check(mismatch == ['L41', 'L42', 'L44', 'L45', 'L47', 'L59'], 'mux differences')
    for row in rows['PINMUX_DISCREPANCIES']:
        k, i, j = row['contact'], row['PIN_row'], row['MUX_row']
        check(pins['C'+i] == k and contacts[k] == row['module_label'], k)
        if j != 'absent':
            check(mux['A'+j] == k and mapped[k] == pins[('E' if k in mismatch else 'D')+i], k)
    evidence['connector'] = dict(unique=len(contacts), matrix_unique=len(grid), missing=0,
                                 duplicates=0, label_differences=delta, mux_contacts=len(mapped),
                                 mux_legacy_labels=mismatch)
    return evidence


def run(files=None):
    tables, rows = base.read_tables(ROOT), derived()
    result = base.validate(tables, files)
    check(not result['errors'], str(result['errors']))
    result['original_conflicts'] = check_records(tables, rows)
    result['rows'] = {k: len(v) for k, v in rows.items()}
    sources = {s['source_id']: s for s in tables[base.CAT]}
    step = json.loads((ROOT/'validation/A05R2_step_validation.json').read_text())
    check(step['archive_sha256'] == sources['STEP']['sha256'] and step['valid'], 'STEP')
    verified = sorted(r['requirement_id'] for r in tables[base.COV]
                      if r['coverage_status'] == 'ACQUIRED_VERIFIED')
    result.update(verified_categories=verified, verified_p0=sum(s <= 'SRC-009' for s in verified),
                  a05='BLOCKED', publisher_authenticated=False, external_files_checked=bool(files))
    if files:
        with zipfile.ZipFile(files / 'STEP.zip') as archive:
            check(archive.namelist() == [r['name'] for r in step['members']], 'STEP members')
            for member in step['members']:
                payload = archive.read(member['name'])
                check(len(payload) == member['size'] and
                      hashlib.sha256(payload).hexdigest() == member['sha256'], 'STEP member hash')
        result.update(inspect(files, sources, rows))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--files', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.files), indent=2, ensure_ascii=False))
    except (ValueError, OSError, KeyError, csv.Error, ET.ParseError, zipfile.BadZipFile) as error:
        sys.exit(f'A05-R2 failed: {error}')
