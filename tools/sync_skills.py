#!/usr/bin/env python3
"""sync_skills.py - skills.md is the SOURCE OF TRUTH for skill tunable data.

Parses the skill table in skills.md (id | rarity | name | description | cd | mp |
effect params) and regenerates the `const SKPARAMS={...};` block in rogue.html
(between the SKPARAMS-START / SKPARAMS-END markers). Cast logic, glyphs and
colors live in the SKILLS registry in code and are never touched here.
Aborts without writing if:
- the table or a row is malformed (id/name/cd/mp/params missing, cd/mp not numeric),
- the params cell is not a simple JS object of numbers,
- the id set no longer matches the SKILLS registry in rogue.html,
- or the resulting rogue.html script does not parse (esprima, if available).
After editing skills.md run:  python tools/sync_skills.py
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent  # repo root — this script lives in tools/
DOC = ROOT / "skills.md"
GAME = ROOT / "rogue.html"
START = "/*SKPARAMS-START"
END = "/*SKPARAMS-END*/"
RARITIES = {"common", "uncommon", "magic", "rare", "epic", "legendary"}  # power-up tiers
NUM = re.compile(r"^-?\d+(?:\.\d+)?$")

def parse_table():
    txt = DOC.read_text(encoding="utf-8")
    rows = []
    for line in txt.splitlines():
        line = line.strip()
        if not line.startswith("|") or "---" in line:
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) != 7 or cells[0] == "id":
            continue
        sid, rar, name, desc, cd, mp, params = cells
        sid = sid.strip("`")
        if not re.fullmatch(r"\w+", sid):
            print(f"bad skill id in row: {cells[0]!r}"); sys.exit(1)
        if rar not in RARITIES:
            print(f"skill {sid}: bad rarity {rar!r} (want one of {sorted(RARITIES)})"); sys.exit(1)
        if not name or not desc:
            print(f"skill {sid}: name/description required"); sys.exit(1)
        if not NUM.match(cd) or not NUM.match(mp):
            print(f"skill {sid}: cd/mp must be plain numbers, got {cd!r}/{mp!r}"); sys.exit(1)
        pm = re.fullmatch(r"`\{(.*)\}`", params)
        if not pm:
            print(f"skill {sid}: params cell must be a backticked {{...}} object"); sys.exit(1)
        kv = []
        for part in pm.group(1).split(","):
            km = re.fullmatch(r"\s*(\w+):(-?\d+(?:\.\d+)?)\s*", part)
            if not km:
                print(f"skill {sid}: bad param {part!r} (want key:number)"); sys.exit(1)
            kv.append((km.group(1), km.group(2)))
        rows.append((sid, rar, name, desc, cd, mp, kv))
    if not rows:
        print("skills.md: no skill rows found in table"); sys.exit(1)
    ids = [r[0] for r in rows]
    if len(set(ids)) != len(ids):
        print("skills.md: duplicate skill id in table"); sys.exit(1)
    return rows

def js_str(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "\'") + "'"

def build_block(rows):
    lines = [START + " — generated from skills.md by `python tools/sync_skills.py`; do not hand-edit*/",
             "const SKPARAMS={"]
    for sid, rar, name, desc, cd, mp, kv in rows:
        # field is `rar`, NOT `r`: several skills use `r` as their radius param —
        # a duplicate object key would silently clobber the rarity
        fields = [f"rar:{js_str(rar)}", f"name:{js_str(name)}", f"cd:{cd}", f"mp:{mp}", f"desc:{js_str(desc)}"]
        fields += [f"{k}:{v}" for k, v in kv]
        lines.append(f"  {sid}:{{{','.join(fields)}}},")
    lines.append("};")
    lines.append(END)
    return "\n".join(lines)

def main():
    rows = parse_table()
    block = build_block(rows)
    src = GAME.read_text(encoding="utf-8")
    m = re.search(r"const SKILLS=\{", src)
    if not m:
        print("rogue.html: SKILLS registry not found"); sys.exit(1)
    reg_ids = re.findall(r"^  (\w+):\{glyph:", src[m.end():m.end() + 30000], re.M)
    doc_ids = [r[0] for r in rows]
    if set(reg_ids) != set(doc_ids):
        print(f"id mismatch: code {sorted(reg_ids)} vs doc {sorted(doc_ids)}"); sys.exit(1)
    b0 = src.index(START)
    b1 = src.index(END) + len(END)
    old = src[b0:b1]
    if old == block:
        print("already in sync:", ", ".join(doc_ids)); return
    new_src = src[:b0] + block + src[b1:]
    try:
        import esprima
        m2 = re.search(r"<script>(.*)</script>", new_src, re.S)
        esprima.parseScript(m2.group(1))
    except ImportError:
        pass
    except Exception as e:
        print("esprima: resulting script does not parse:", e); sys.exit(1)
    GAME.write_text(new_src, encoding="utf-8")
    print("skills.md -> rogue.html OK:", ", ".join(doc_ids))

if __name__ == "__main__":
    main()
