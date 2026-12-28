"""Inspect native KiCad sources offline, or run a separate synthetic qualification."""
import argparse
from decimal import InvalidOperation
import json
from pathlib import Path
import subprocess
import sys
from xml.etree import ElementTree as ET

from kicad_source import qualification
from kicad_source.reconcile import verify

STATUS = ["SUCCESS", "POLICY_VIOLATION", "INVALID_INPUT", "UNSUPPORTED_FEATURE",
          "MISSING_EVIDENCE", "TOOL_EXECUTION_FAILURE"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--schematic", type=Path)
    mode.add_argument("--self-test", type=Path, metavar="NEW_DIRECTORY")
    for name in ("project", "policy", "netlist", "erc-report", "evidence", "output"):
        parser.add_argument("--"+name, type=Path)
    parser.add_argument("--library", action="append", default=[], metavar="NICKNAME=FILE")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--offline", action="store_true", help="Forbid native tool invocation")
    args = parser.parse_args(argv)
    try:
        if args.output and args.output.exists():
            raise ValueError("Choose a new JSON output path")
        if args.self_test:
            if any((args.offline, args.project, args.library, args.policy, args.netlist,
                    args.erc_report, args.evidence)):
                parser.error("Self-test takes only a fresh directory and optional --output")
            report = qualification.run(args.self_test)
            code = int(bool(report["failed"]))
            summary = json.dumps(report["stats"], sort_keys=True)+" failed="+str(report["failed"])
        else:
            libraries = {}
            for item in args.library:
                name, sep, path = item.partition("=")
                if not sep or not name or name in libraries:
                    parser.error("Use one NICKNAME=FILE per library")
                libraries[name] = Path(path)
            report = verify(args.schematic, args.project, libraries, args.policy, args.netlist,
                            args.erc_report, args.evidence, args.strict)
            code = report["exit"]
            summary = " ".join(f"{k}={len(report[k])}" for k in ("sheets","symbols","objects","findings"))
            summary += " "+",".join(report["classifications"])+" electrical qualification withheld"
        report["status"] = STATUS[code]
        if args.output:
            with args.output.open("x") as file:
                json.dump(report, file, indent=2, sort_keys=True)
                file.write("\n")
        print(STATUS[code], summary)
        return code
    except (RuntimeError, subprocess.SubprocessError) as error:
        code, detail = 5, str(error)
    except (ValueError, KeyError, IndexError, AttributeError, TypeError, InvalidOperation,
            ET.ParseError, OSError, RecursionError) as error:
        code = 5 if isinstance(error, OSError) and args.self_test and error.filename == "kicad-cli" else 2
        detail = str(error)
    print(STATUS[code], detail, file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
