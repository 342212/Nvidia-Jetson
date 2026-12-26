"""Offline checks of the A05-R3 identity snapshot. Requires the A05 evidence directory."""
import argparse
import csv
import json
import re
import subprocess
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import validate_sources as base

ROOT = base.ROOT
CODES = ('900-13701-0050-000', '900-13701-0050-0A0')
OWNER_PCNS = {'PCN210341', 'PCN210100'}
INDEX_PCNS = {'PCN211461', 'PCN211462', 'PCN214041'}
# Limit matches to module-shaped identifiers, not unrelated numbers in geometry.
TOKENS = re.compile(rb'(?i)\b(?:P?3701[-_ ]\d{4}|900[- ]13701[- ]\d{4}[- ][a-z0-9]{3}'
                    rb'|DA[- ]11090[- ]001|PCN[\s_:#-]*\d{5,}|210341|210100)\b')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def register(path, key):
    result = {}
    with (ROOT / path).open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f, strict=True):
            require(None not in row and all(v and v.strip() for v in row.values()), path)
            require(row[key] not in result, 'duplicate ' + row[key])
            result[row[key]] = row
    return result


def scan(path):
    """Search extracted PDF text, archive names and raw member bytes. No macro execution."""
    hits = set()

    def search(data):
        hits.update(t.upper().decode() for t in TOKENS.findall(data))

    if path.suffix == '.pdf':
        search(subprocess.check_output(['pdftotext', '-layout', str(path), '-']))
    elif zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                search(name.encode())
                search(z.read(name))
    else:
        search(path.read_bytes())
    return sorted(hits)


def check_identity(rows, sources, gpio):
    target = rows['TARGET']
    codes = (target['commercial_ordering_number'], target['alternative_ordering_numbers'])
    require(codes == CODES and target['ordering_status'] == 'OWNER_LEADS_ONLY', 'ordering claims')
    require(set(target['pcn_leads'].split()) == OWNER_PCNS, 'owner notice references')
    for key, ram in [('TARGET', '64 GB LPDDR5'), ('JAO32', '32 GB LPDDR5'),
                     ('JAOI', '64 GB LPDDR5 with ECC support')]:
        r = rows[key]
        require(r['memory'] == ram and r['storage'] == '64 GB eMMC 5.1', key)
        require(all(r[f] == 'UNKNOWN' for f in ('assembly_identifier', 'board_id', 'board_sku')),
                'unsupported product-to-board link')
    compatible = set(re.findall(r'p3737-0000\+p3701-(\d{4})', gpio))
    require(compatible == {'0000', '0001', '0004', '0005', '0008'}, 'GPIO evidence')
    require(set(rows) == {'TARGET', 'JAO32', 'JAOI'} | {'B'+s for s in compatible}, 'variant set')
    for key, r in rows.items():
        require(set(r['source_ids'].split()) <= sources, key+' source IDs')
        require(r['hardware_fab'] == r['hardware_revision'] == 'UNKNOWN', key+' FAB')
        if key != 'TARGET':
            require(r['commercial_ordering_number'] == r['alternative_ordering_numbers']
                    == r['ordering_status'] == r['pcn_leads'] == 'UNKNOWN', key+' procurement')
        if key.startswith('B'):
            sku = key[1:]
            require(r['board_id'] == '3701' and r['board_sku'] == sku
                    and r['assembly_identifier'] == 'P3701-'+sku, key+' identity')
            for field in ('commercial_product_name', 'production_status', 'memory', 'storage', 'module_power'):
                require(r[field] == 'UNKNOWN', key+' unsupported '+field)
    return sorted(compatible)


def check_notices(notices, releases):
    found = defaultdict(list)
    for i, release in enumerate(releases):
        tooltip = release.get('releaseNotes', {}).get('releaseNotesTooltip', '')
        for number in re.findall(r'\bPCN\s*(\d{6})\b', tooltip, re.I):
            found['PCN'+number].append(f"{release['title']} releases[{i}]")
    require(set(found) == INDEX_PCNS and set(notices) == OWNER_PCNS | INDEX_PCNS, 'PCN inventory')
    for number, r in notices.items():
        if number in found:
            require(r['source_id'] == 'JP' and r['evidence_status'] == 'INDEX_MENTION_ONLY'
                    and found[number][0] in r['evidence_location'], number)
        else:
            require(r['source_id'] == 'OWNER_B' and r['evidence_status'] == 'OWNER_LEAD_ONLY', number)
        for field in ('official_title', 'publication_date', 'effective_date', 'affected_ordering_codes',
                      'affected_hardware_revisions', 'change_description', 'carrier_board_implications',
                      'firmware_implications', 'mechanical_implications', 'target_applicability'):
            require(r[field] == 'UNKNOWN', number+' unsupported '+field)
    return dict(found)


def run(files):
    tables = base.read_tables(ROOT)
    audit = base.validate(tables, files)
    require(audit['metadata_valid'], str(audit['errors']))
    paths = {r['source_id']: files / (r['source_id']+'.'+r['file_format'].lower())
             for r in tables[base.CAT] if r['verification_status'] in base.ACQUIRED
             and r['source_id'] not in base.LOCAL}
    rows = register('engineering/architecture/MODULE_IDENTITY_MATRIX.csv', 'record_id')
    notices = register('engineering/requirements/PRODUCT_CHANGE_NOTICES.csv', 'notice_id')
    skus = check_identity(rows, paths.keys(), paths['GPIO'].read_text())
    mentions = check_notices(notices, json.loads(paths['JP'].read_text())['releases'])
    hits = {key: scan(path) for key, path in paths.items()}
    for key, tokens in hits.items():
        for token in tokens:
            require((key in {'DT', 'GPIO'} and token.startswith('P3701-')) or
                    (key == 'JP' and token.replace(' ', '') in INDEX_PCNS),
                    'Review additional reference in '+key+': '+token)
    verified = sorted(r['requirement_id'] for r in tables[base.COV]
                      if r['coverage_status'] == 'ACQUIRED_VERIFIED')
    step = json.loads((ROOT/'validation/A05R2_step_validation.json').read_text())
    require(step['target_applicability'] == 'REVIEW_REQUIRED' and step['span'] == [87, 100, 16.29],
            'STEP baseline')
    return dict(task='A05-R3', validation='PASS', identity='REVIEW_REQUIRED',
                product=rows['TARGET']['commercial_product_name'], confirmed_assembly=None,
                confirmed_order_codes=[], owner_order_leads=CODES, fab=None, hardware_revision=None,
                software_board_skus=skus, owner_pcn_leads=sorted(OWNER_PCNS),
                release_index_mentions=mentions, confirmed_applicable_notices=[],
                verified_categories=verified, p0_verified=sum(s <= 'SRC-009' for s in verified),
                total_verified=len(verified), p0_categories=9, categories=26,
                step_applicability=step['target_applicability'], matched_files=len(audit['file_checks']),
                source_warnings=audit['warnings'], offline_identifier_matches=hits)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--files', type=Path, required=True)
    try:
        print(json.dumps(run(parser.parse_args().files), indent=2))
    except (ValueError, OSError, KeyError, csv.Error, subprocess.CalledProcessError) as error:
        sys.exit(f'A05-R3 failed: {error}')
