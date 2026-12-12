#!/usr/bin/env python3
"""sync_skills.py - skills.md is the SOURCE OF TRUTH for the skill registry.

Pushes the JS block between <!--SKILLS_JS--> markers in skills.md into the
`const SKILLS={...};` registry in rogue.html. Aborts without writing if:
- the markers/block are missing in the doc,
- a skill entry is missing required fields (name/glyph/col/cd/mp/desc/cast),
- the new registry block has unbalanced brackets,
- or the resulting rogue.html script does not parse (esprima, if available).
After editing skills.md run:  python sync_skills.py
"""
import re, sys, pathlib

DOC = pathlib.Path("skills.md")
GAME = pathlib.Path("rogue.html")
REQUIRED = ("name:", "glyph:", "col:", "cd:", "mp:", "desc:", "cast(")

def doc_block():
    txt = DOC.read_text(encoding="utf-8")
    m = re.search(r"<!--SKILLS_JS-->\n(.*?)\n<!--/SKILLS_JS-->", txt, re.S)
    if not m:
        print("skills.md: SKILLS_JS marker block not found"); sys.exit(1)
    return m.group(1)

def validate(block):
    if not block.startswith("const SKILLS={"):
        print("block must start with 'const SKILLS={'"); sys.exit(1)
    if not block.rstrip().endswith("};"):
        print("block must end with '};'"); sys.exit(1)
    # per-entry sanity: split on "  <id>:{name:"
    ids = re.findall(r"^  (\w+):\{name:", block, re.M)
    if not ids:
        print("no skill entries found (expected lines like \"  firanova:{name:...\")"); sys.exit(1)
    for i, skid in enumerate(ids):
        a = block.index("  " + skid + ":{name:")
        b = block.index("  " + ids[i + 1] + ":{name:") if i + 1 < len(ids) else len(block)
        entry = block[a:b]
        for req in REQUIRED:
            if req not in entry:
                print(f"skill {skid} is missing {req}"); sys.exit(1)
    # bracket balance
    bal = {"{": 0, "[": 0, "(": 0}
    pairs = {"}": "{", "]": "[", ")": "("}
    in_s = None
    j = 0
    while j < len(block):
        c = block[j]
        if in_s:
            if c == "\\": j += 2; continue
            if c == in_s: in_s = None
        elif c in "'\"`": in_s = c
        elif c == "/" and block[j:j+2] == "//":
            k = block.find("\n", j); j = len(block) if k < 0 else k; continue
        elif c == "/" and block[j:j+2] == "/*":
            k = block.find("*/", j+2); j = len(block) if k < 0 else k+2; continue
        elif c in bal: bal[c] += 1
        elif c in pairs:
            bal[pairs[c]] -= 1
            if bal[pairs[c]] < 0:
                print(f"unbalanced {c!r} in block"); sys.exit(1)
        j += 1
    if any(v != 0 for v in bal.values()):
        print(f"unbalanced brackets in block: {bal}"); sys.exit(1)
    return ids

def main():
    block = doc_block()
    ids = validate(block)
    src = GAME.read_text(encoding="utf-8")
    b0 = src.index("const SKILLS={")
    b1 = src.index("\n};\n", b0) + 4
    old = src[b0:b1]
    if old == block + "\n":
        print("already in sync:", ", ".join(ids)); return
    new_src = src[:b0] + block + "\n" + src[b1:]
    # esprima check on the full inline script if available
    try:
        import esprima
        m = re.search(r"<script>(.*)</script>", new_src, re.S)
        esprima.parseScript(m.group(1))
    except ImportError:
        pass
    except Exception as e:
        print("esprima: resulting script does not parse:", e); sys.exit(1)
    GAME.write_text(new_src, encoding="utf-8")
    print("skills.md -> rogue.html OK:", ", ".join(ids))

if __name__ == "__main__":
    main()
