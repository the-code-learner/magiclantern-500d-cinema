"""Inventory PTP registrations in a checked-out upstream tree.
Absence from this report does not establish that an opcode is unused in ROM.
"""
import argparse
import re
from pathlib import Path

PATTERN = re.compile(r"\b(PTP_HANDLER|REGISTER_PTP_HANDLER|ptp_register_handler)\s*\(\s*([^,\n)]+)")
def inventory(root):
    for p in sorted(root.rglob("*")):
        if p.suffix not in (".c", ".h", ".S") or not p.is_file():
            continue
        if any(part in (".git", "build") for part in p.relative_to(root).parts):
            continue
        for n,line in enumerate(p.read_text(errors="replace").splitlines(),1):
            for m in PATTERN.finditer(line):
                yield str(p.relative_to(root)), n, m.group(1), m.group(2).strip()

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    args=parser.parse_args()
    if not args.root.is_dir():
        parser.error("upstream directory missing")
    for path,line,kind,opcode in inventory(args.root):
        print(f"{path}:{line}: {kind} {opcode}")
    print("Source inventory only; Canon ROM collisions remain unverified.")
