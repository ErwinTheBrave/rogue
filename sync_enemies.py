#!/usr/bin/env python3
"""sync_enemies.py - enemies.md is the SOURCE OF TRUTH for enemy stats.

Parses the base-stats table and the XP-reward table in enemies.md and
patches rogue.html in place:
  * ETYPES[key]: name, hp, dmg, armor, evasion, speed, range (+ wraith's minRange),
    w, h, kb, minFloor
  * enemyXp(): the per-type formula from the base table's 'XP formula' column
    (the static xp: field inside ETYPES is a code-only fallback, left untouched)
Code-only fields (tex, col, tip, ranged, projSpeed, hover, alpha, wd)
are left untouched. After editing enemies.md run:  python sync_enemies.py
"""
import re, sys, pathlib

DOC = pathlib.Path("enemies.md")
GAME = pathlib.Path("rogue.html")

ROW = re.compile(r"^\|\s*`(\w+)`\s*\|\s*([^|]+?)\s*\|(.+?)\|\s*$")
NUM = r"([+-]?[\d.]+)"

def fmt(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return s if s not in ("", "-0") else "0"

def parse_base(lines):
    """-> {key: {field: value}} from the 'Base stats' table"""
    stats, header = {}, None
    for ln in lines:
        if ln.startswith("| key | display |"):
            header = [c.strip() for c in ln.strip().strip("|").split("|")]; continue
        m = ROW.match(ln)
        if not m or not header: continue
        key, disp = m.group(1), m.group(2)
        cells = [c.strip() for c in m.group(0).strip().strip("|").split("|")][2:]
        d = dict(zip(header[2:], cells))
        num = lambda s: float(s.replace("**", ""))
        st = {"name": disp, "hp": int(num(d["HP"])), "dmg": int(num(d["DMG"])),
              "armor": int(num(d["armor"])), "eva": num(d["evasion"]),
              "speed": num(d["speed"]), "minFloor": int(num(d["minFloor"])),
              "kb": num(d["kb resist"]),
              "xpExpr": parse_formula(d["XP formula"].strip().strip("`").strip())}
        rng = d["attack range"]
        mr = re.search(NUM + r"\s*\(min\s*" + NUM + r"\)", rng)
        st["range"] = num(mr.group(1)) if mr else num(rng)
        if mr: st["minRange"] = num(mr.group(2))
        w, h = d["size (w\u00d7h)"].split("\u00d7")
        st["w"], st["h"] = float(w), float(h)
        stats[key] = st
    return stats

def parse_formula(formula):
    """'19 + floor', '50 + floor\u00d72', '125 + floor*5' -> '19+f', '50+f*2', ..."""
    formula = formula.replace("`", "")
    parts = [p.strip() for p in formula.split("+")]
    const = float(parts[0])
    mult = 1
    for p in parts[1:]:
        m = re.fullmatch(r"floor(?:\s*[\u00d7x*]\s*([\d.]+))?", p, re.I)
        if not m: raise ValueError("bad floor term: " + p)
        if m.group(1): mult *= float(m.group(1))
    c = fmt(const)
    if mult == 1: return c + "+f"
    return c + "+f*" + fmt(mult)

FIELD_RE = {  # field -> regex applied inside the one ETYPES line for the key
    "name":     re.compile(r"(name:')[^']*(')"),
    "hp":       re.compile(r"(hp:\s*)" + NUM),
    "dmg":      re.compile(r"(?<![A-Za-z])(dmg:\s*)" + NUM),
    "armor":    re.compile(r"(?<![A-Za-z])(armor:\s*)" + NUM),
    "eva":      re.compile(r"(?<![A-Za-z])(eva:\s*)" + NUM),
    "speed":    re.compile(r"(speed:\s*)" + NUM),
    "range":    re.compile(r"(?<![A-Za-z])(range:\s*)" + NUM),
    "minRange": re.compile(r"(minRange:\s*)" + NUM),
    "minFloor": re.compile(r"(minFloor:\s*)" + NUM),
    "w":        re.compile(r"(?<![A-Za-z])(w:\s*)" + NUM),
    "h":        re.compile(r"(?<![A-Za-z])(h:\s*)" + NUM),
    "kb":       re.compile(r"(kb:\s*)" + NUM),
}

def main():
    lines = DOC.read_text(encoding="utf-8").splitlines()
    stats = parse_base(lines)
    if not stats: print("no base-stat rows parsed from enemies.md"); sys.exit(1)
    src = GAME.read_text(encoding="utf-8")

    # locate the ETYPES block
    b0 = src.index("const ETYPES={")
    b1 = src.index("\n};", b0) + 3
    block = src[b0:b1]

    keys_in_code = set(re.findall(r"^  (\w+):\s*\{", block, re.M))
    if keys_in_code != set(stats):
        print("ETYPES/doc key mismatch. code:", sorted(keys_in_code), "doc:", sorted(stats)); sys.exit(1)

    n = 0
    for key, st in stats.items():
        m = re.search(r"^  " + key + r":\s*\{.*$", block, re.M)
        if not m: print("no ETYPES line for", key); sys.exit(1)
        line, ln0 = m.group(0), 0
        for f, v in st.items():
            if f == "xpExpr": continue  # patched into enemyXp(), not ETYPES
            pat = FIELD_RE[f]
            rep = (r"\g<1>" + str(v) + r"\g<2>") if f == "name" else r"\g<1>" + fmt(v)
            line, cnt = pat.subn(rep, line, count=1)
            if cnt != 1:
                # minRange may be absent (only wraith doc row has it) -> append after range
                if f == "minRange":
                    line2, cnt = re.subn(r"((?<![A-Za-z])range:\s*" + NUM + r")",
                                         r"\g<1>,minRange:" + fmt(v), line, count=1)
                    if cnt == 1: line = line2; n += 1; continue
                print(f"field {f} not patchable for {key}: {line}"); sys.exit(1)
            n += 1
        block = block[:m.start()] + line + block[m.end():]
    src = src[:b0] + block + src[b1:]

    # enemyXp switch cases — one per base-stat row, from its XP formula column
    for k, st in stats.items():
        pat = re.compile(r"(case '" + k + r"'\s*:return\s*)[^;]+(;)", re.I)
        src, cnt = pat.subn(r"\g<1>" + st["xpExpr"] + r"\g<2>", src, count=1)
        if cnt != 1: print("enemyXp case not found for", k); sys.exit(1)

    GAME.write_text(src, encoding="utf-8")
    print(f"patched {n} ETYPES fields for {len(stats)} enemies + {len(stats)} XP formulas")

if __name__ == "__main__":
    main()
