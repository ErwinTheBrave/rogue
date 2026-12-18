#!/usr/bin/env python3
"""sync_powers.py - powers.md is the SOURCE OF TRUTH for the power-up pool.

Regenerates the POWERUPS array in rogue.html from the table in powers.md.
Columns: id | rarity | name | description | effect (plain player-stat JS).
Aborts without writing if the id set differs between doc and code, or a row
is malformed. After editing powers.md run:  python tools/sync_powers.py
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent  # repo root — this script lives in tools/
DOC = ROOT / "powers.md"
GAME = ROOT / "rogue.html"
VALID_R = {"common", "uncommon", "magic", "rare", "epic", "legendary"}

def parse_doc():
    rows, on = [], False
    for ln in DOC.read_text(encoding="utf-8").splitlines():
        if ln.startswith("## Pool"): on = True; continue
        if on and ln.startswith("## "): break
        if not on or ln.startswith("| id |") or ln.startswith("|---"): continue
        m = re.match(r"^\|\s*`(\w+)`\s*\|\s*(\w+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*`([^`]+)`\s*\|\s*$", ln)
        if not m: continue
        pid, rar, name, desc, eff = m.groups()
        if rar not in VALID_R:
            print(f"bad rarity {rar!r} for {pid}"); sys.exit(1)
        if not re.search(r"player\.", eff) or not eff.endswith(";"):
            print(f"effect must be player-stat JS ending with ';' ({pid}): {eff}"); sys.exit(1)
        rows.append((pid, rar, name, desc, eff))
    return rows

def main():
    rows = parse_doc()
    if not rows: print("no pool rows parsed from powers.md"); sys.exit(1)
    src = GAME.read_text(encoding="utf-8")
    b0 = src.index("const POWERUPS=[")
    b1 = src.index("\n];", b0) + 3

    ids_code = set(re.findall(r"\{id:'(\w+)'", src[b0:b1]))
    ids_doc = {r[0] for r in rows}
    if ids_code != ids_doc:
        print("POWERUPS/doc id mismatch. code-only:", sorted(ids_code - ids_doc),
              "doc-only:", sorted(ids_doc - ids_code)); sys.exit(1)

    out = ["const POWERUPS=["]
    for pid, rar, name, desc, eff in rows:
        d = desc.replace("\\", "\\\\").replace("'", "\\'")
        out.append(f"  {{id:'{pid}', r:'{rar}', name:'{name}', desc:'{d}', f:()=>{{{eff}}}}},")
    out.append("];")
    block = "\n".join(out)
    GAME.write_text(src[:b0] + block + src[b1:], encoding="utf-8")
    print(f"regenerated POWERUPS: {len(rows)} power-ups from powers.md")

if __name__ == "__main__":
    main()
