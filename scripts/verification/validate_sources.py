"""A05 metadata and integrity checks. Network access is opt-in."""
import argparse
import csv
import hashlib
import json
import re
import sys
import zipfile
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
CAT = 'documentation/nvidia/A05_SOURCE_CATALOG.csv'
COV = 'engineering/requirements/SOURCE_COVERAGE.csv'
MAP = 'engineering/risks/A05_RISK_EVIDENCE.csv'
RISKS = 'engineering/risks/INITIAL_RISK_REGISTER.csv'
LOCAL = {'LOCAL-ENV': 'validation/A04-R_environment.json'}
FIELDS = {
    CAT: ('source_id title publisher document_number revision publication_date module_variant '
          'hardware_revision bsp_release landing_url download_url access_status retrieval_date '
          'file_format file_size_bytes sha256 redistribution_status relevant_sections verification_status notes'),
    COV: ('requirement_id engineering_area source_id document_revision section page table_or_figure '
          'coverage_status remaining_gap related_risk_id'),
    MAP: 'risk_id priority source_id evidence_location evidence_status remaining_verification dependent_tasks',
    RISKS: 'risk_id priority status area evidence impact closure_criterion',
}
ACQUIRED = {'ACQUIRED_VERIFIED', 'ACQUIRED_REVIEW_REQUIRED'}
ACCESS = {k: ACQUIRED for k in ('USER_SUPPLIED', 'PUBLIC', 'REPOSITORY')}
ACCESS['PUBLIC'] = ACQUIRED | {'OFFICIAL_LINK_VERIFIED'}
for state in ('AUTHENTICATION_REQUIRED', 'NETWORK_BLOCKED', 'NOT_FOUND', 'SUPERSEDED', 'NOT_APPLICABLE'):
    ACCESS[state] = {state}
UNKNOWN = {'', 'UNKNOWN', 'TBD', 'N/A', 'UNVERIFIED'}


def read_tables(root):
    tables = {}
    for name, fields in FIELDS.items():
        with (root / name).open(encoding='utf-8', newline='') as stream:
            reader = csv.DictReader(stream, strict=True)
            if reader.fieldnames != fields.split():
                raise ValueError(f'{name}: incorrect header')
            rows = list(reader)
            if not rows or any(None in row or None in row.values() for row in rows):
                raise ValueError(f'{name}: empty table or wrong width')
            tables[name] = rows
    return tables


def valid_url(url):
    try:
        u = urlsplit(url)
        return (u.scheme == 'https' and u.username is None and u.port in (None, 443)
                and bool(re.fullmatch(r'(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}', u.hostname or ''))
                and not re.search(r'[\s\\]|%(?![a-fA-F0-9]{2})', url))
    except ValueError:
        return False


def probe(url):
    """Only inspect availability. Never store returned bodies, login URLs or headers."""
    try:
        with urlopen(Request(url, headers={'User-Agent': 'ORION-X64-A05/1'}), timeout=10) as response:
            body = response.read(4096).lower()
            if (re.search(r'/(?:login|sign-in|signin)(?:/|$)', urlsplit(response.url).path)
                    or b'type="password"' in body):
                return 'AUTHENTICATION_REQUIRED'
            return 'REACHABLE_' + str(response.status)
    except HTTPError as exc:
        return {401: 'AUTHENTICATION_REQUIRED', 403: 'ACCESS_DENIED_403',
                404: 'NOT_FOUND', 407: 'NETWORK_BLOCKED'}.get(exc.code, f'HTTP_{exc.code}')
    except (URLError, OSError) as exc:
        return 'NETWORK_BLOCKED' if 'tunnel connection failed: 403' in str(exc).lower() else 'NETWORK_ERROR'


def file_check(path, row):
    try:
        data = path.read_bytes()
        if str(len(data)) != row['file_size_bytes'] or hashlib.sha256(data).hexdigest() != row['sha256']:
            return 'size or SHA-256 mismatch'
        if data.lstrip().lower().startswith((b'<!doctype html', b'<html')) and row['file_format'] != 'HTML':
            return 'unexpected HTML'
        if row['file_format'] == 'PDF' and not (data.startswith(b'%PDF-') and b'%%EOF' in data[-1024:]):
            return 'invalid PDF signature or trailer'
        if row['file_format'] == 'JSON':
            json.loads(data)
        if row['file_format'] in {'ZIP', 'XLSM', 'NVXLSX'}:
            with zipfile.ZipFile(path) as archive:
                if archive.testzip() is not None:
                    return 'archive CRC failure'
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError) as exc:
        return f'unavailable or invalid file ({type(exc).__name__})'
    return 'MATCH'


def validate(tables, files=None, root=ROOT):
    errors, warnings, checked = [], [], {}
    sources, documents, hashes, urls = {}, set(), set(), set()
    for r in tables[CAT]:
        key, status = r['source_id'], r['verification_status']
        if not re.fullmatch('[A-Z][A-Z0-9_-]*', key) or key in sources:
            errors.append(f'{key}: invalid or duplicate source ID')
        sources[key] = r
        access = r['access_status']
        if status not in ACCESS.get(access, set()):
            errors.append(f'{key}: invalid or contradictory access and verification statuses')
        for field in ('publisher', 'title', 'module_variant', 'hardware_revision', 'bsp_release',
                      'relevant_sections', 'redistribution_status', 'file_format', 'revision'):
            if not r[field].strip() or (r[field].upper().strip() in UNKNOWN and field != 'revision'):
                errors.append(f'{key}: missing {field}')
        if r['revision'].upper().strip() in UNKNOWN:
            (errors if status == 'ACQUIRED_VERIFIED' else warnings).append(f'{key}: unknown revision')
        try:
            date.fromisoformat(r['retrieval_date'])
        except ValueError:
            errors.append(f'{key}: invalid retrieval date')
        ident = r['document_number'] if r['document_number'] not in UNKNOWN else r['title']
        identity = tuple(' '.join(v.lower().split()) for v in (r['publisher'], ident, r['revision']))
        if identity in documents:
            errors.append(f'{key}: duplicate document and revision')
        documents.add(identity)
        if (key in LOCAL) != (access == 'REPOSITORY'):
            errors.append(f'{key}: invalid repository source')
        if key not in LOCAL and not valid_url(r['landing_url']):
            errors.append(f'{key}: invalid landing URL')
        if r['download_url'] and not valid_url(r['download_url']):
            errors.append(f'{key}: invalid download URL')
        digest = r['sha256']
        if status not in ACQUIRED:
            if digest or r['file_size_bytes']:
                errors.append(f'{key}: unacquired source claims file evidence')
            continue
        if not re.fullmatch('[0-9a-f]{64}', digest) or not re.fullmatch('[1-9][0-9]*', r['file_size_bytes']):
            errors.append(f'{key}: invalid SHA-256 or size')
        if digest in hashes or (r['download_url'] and r['download_url'] in urls):
            errors.append(f'{key}: duplicate file or download')
        hashes.add(digest)
        urls.add(r['download_url'])
        if key in LOCAL:
            path = root / LOCAL[key]
        elif files is not None:
            if not re.fullmatch('[A-Z][A-Z0-9_-]*', key) or not re.fullmatch('[A-Z0-9]+', r['file_format']):
                errors.append(f'{key}: unsafe file identifier')
                continue
            path = files / (key + '.' + r['file_format'].lower())
        else:
            checked[key] = 'EXTERNAL_NOT_CHECKED'
            continue
        checked[key] = file_check(path, r)
        if checked[key] != 'MATCH':
            errors.append(f'{key}: {checked[key]}')

    risks = {r['risk_id']: r['priority'] for r in tables[RISKS] if r['status'] == 'OPEN'}
    seen, mapped, primary = set(), set(), {}
    for table in (COV, MAP):
        for r in tables[table]:
            key = r['source_id']
            if key not in sources:
                errors.append(f'{key}: source missing from catalog')
                continue
            if not all(v.strip() for v in r.values()):
                errors.append(f'{key}: incomplete mapping')
            status = sources[key]['verification_status']
            if table == COV:
                req = r['requirement_id']
                pair = (req, key)
                if pair in seen or not re.fullmatch(r'SRC-(00[1-9]|01\d|02[0-6])', req):
                    errors.append(f'{pair}: duplicate or invalid mapping')
                seen.add(pair)
                if r['document_revision'] != sources[key]['revision']:
                    errors.append(f'{pair}: mismatched revision')
                if not set(r['related_risk_id'].split()) <= risks.keys():
                    errors.append(f'{req}: unknown or closed risk')
                state = r['coverage_status']
                if state != 'SUPPORT_ONLY':
                    if req in primary:
                        errors.append(f'{req}: multiple primary dispositions')
                    primary[req] = state
            else:
                rid = r['risk_id']
                state = r['evidence_status']
                if risks.get(rid) != r['priority']:
                    errors.append(f'{rid}: risk missing or wrong priority')
                mapped.add(rid)
            partial = state == 'SUPPORT_ONLY' or (table == COV and state == 'PARTIAL')
            if (partial and status not in ACQUIRED) or (not partial and state != status):
                errors.append(f'{key}: inconsistent evidence status')
    if set(primary) != {f'SRC-{n:03}' for n in range(1, 27)}:
        errors.append('incomplete SRC-001 through SRC-026 coverage')
    if mapped != risks.keys():
        errors.append('incomplete open-risk mapping')
    return {'errors': errors, 'warnings': warnings, 'file_checks': checked,
            'source_records': dict(Counter(r['verification_status'] for r in tables[CAT])),
            'requirements': dict(Counter(primary.values())), 'mapped_open_risks': sorted(mapped),
            'metadata_valid': not errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--files', type=Path, help='Require external source_id.extension files here')
    parser.add_argument('--online', action='store_true', help='Check access without changing source status')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    try:
        tables = read_tables(ROOT)
        result = validate(tables, args.files)
        if args.online and result['metadata_valid']:
            urls = {r[f] for r in tables[CAT] for f in ('landing_url', 'download_url') if r[f]}
            result['url_availability_only'] = {u: probe(u) for u in sorted(urls)}
    except (ValueError, OSError, csv.Error) as exc:
        result = {'metadata_valid': False, 'errors': [str(exc)]}
    report = json.dumps(result, indent=2, sort_keys=True) + '\n'
    if args.output:
        args.output.write_text(report, encoding='utf-8')
    else:
        sys.stdout.write(report)
    return 0 if result['metadata_valid'] else 1


if __name__ == '__main__':
    sys.exit(main())
