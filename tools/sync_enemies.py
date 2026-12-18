#!/usr/bin/env python3
"""sync_enemies.py - enemies.md is the SOURCE OF TRUTH for enemy stats.

Parses the base-stats table in enemies.md and patches rogue.html in place:
  * ETYPES[key]: name, hp, dmg, dmg2 (extra magical damage, e.g. mimic), dmg3 (extra chaos
    damage, e.g. demon — only patched when nonzero), armor, marmor (magic armor,
    independent of armor), evasion, speed, range (+ wraith's minRange),
    w, h, kb, minFloor, wd (windup), atkCd (cooldown)
  * enemyXp(): the per-type value from the base table's 'XP formula' column —
    a bare number is flat XP, 'N + floor×M' still works (the static xp: field
    inside ETYPES is a code-only fallback, left untouched)
  * the derived 'Attack speed' table (full cycle = wd+atkCd, attacks/s = 1/cycle)
Code-only fields (tex, col, tip, ranged, projSpeed, hover, alpha, replaces,
summonEvery/summonMax/summonType) are left untouched. After editing enemies.md
run:  python tools/sync_enemies.py
"""
import re, sys, math, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent  # repo root — this script lives in tools/
DOC = ROOT / "enemies.md"
GAME = ROOT / "rogue.html"

ROW = re.compile(r"^\|\s*`([\w-]+)`\s*\|\s*([^|]+?)\s*\|(.+?)\|\s*$")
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
              "dmg2": int(num(d["magic DMG"])),
              "dmg3": int(num(d.get("chaos DMG", "0"))),
              "armor": int(num(d["armor"])), "marmor": int(num(d["magic armor"])),
              "eva": num(d["evasion"]),
              "speed": num(d["speed"]), "minFloor": int(num(d["minFloor"])),
              "wd": num(d["windup (s)"]), "atkCd": num(d["cooldown (s)"]),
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
    """'19 + floor', '50 + floor×2', '125 + floor*5' -> '19+f', '50+f*2', ...
    a bare number ('20') is flat XP -> '20' (no floor term)."""
    formula = formula.replace("`", "")
    parts = [p.strip() for p in formula.split("+")]
    const = float(parts[0])
    mult = 1
    has_floor = False
    for p in parts[1:]:
        m = re.fullmatch(r"floor(?:\s*[\u00d7x*]\s*([\d.]+))?", p, re.I)
        if not m: raise ValueError("bad floor term: " + p)
        has_floor = True
        if m.group(1): mult *= float(m.group(1))
    c = fmt(const)
    if not has_floor: return c          # flat XP — no floor scaling
    if mult == 1: return c + "+f"
    return c + "+f*" + fmt(mult)

FIELD_RE = {  # field -> regex applied inside the one ETYPES line for the key
    "name":     re.compile(r"(name:')[^']*(')"),
    "hp":       re.compile(r"(hp:\s*)" + NUM),
    "dmg":      re.compile(r"(?<![A-Za-z])(dmg:\s*)" + NUM),
    "dmg2":     re.compile(r"(?<![A-Za-z0-9])(dmg2:\s*)" + NUM),
    "dmg3":     re.compile(r"(?<![A-Za-z0-9])(dmg3:\s*)" + NUM),
    "armor":    re.compile(r"(?<![A-Za-z])(armor:\s*)" + NUM),
    "marmor":   re.compile(r"(?<![A-Za-z])(marmor:\s*)" + NUM),
    "eva":      re.compile(r"(?<![A-Za-z])(eva:\s*)" + NUM),
    "speed":    re.compile(r"(speed:\s*)" + NUM),
    "range":    re.compile(r"(?<![A-Za-z])(range:\s*)" + NUM),
    "minRange": re.compile(r"(minRange:\s*)" + NUM),
    "minFloor": re.compile(r"(minFloor:\s*)" + NUM),
    "wd":      re.compile(r"(?<![A-Za-z])(wd:\s*)" + NUM),
    "atkCd":   re.compile(r"(?<![A-Za-z])(atkCd:\s*)" + NUM),
    "w":        re.compile(r"(?<![A-Za-z])(w:\s*)" + NUM),
    "h":        re.compile(r"(?<![A-Za-z])(h:\s*)" + NUM),
    "kb":       re.compile(r"(kb:\s*)" + NUM),
}

def fmt2(v):
    """cycle display: two decimals, trailing zeros stripped, at least one decimal"""
    s = f"{v:.2f}".rstrip("0")
    return s + "0" if s.endswith(".") else s

def regen_attack_table(src, stats):
    """rewrite the derived attack-speed table rows: cycle = wd+atkCd, attacks/s = 1/cycle"""
    disp = {st["name"]: st for st in stats.values()}
    lines, out, i = src.splitlines(), [], 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("| enemy | full cycle"):
            out.append(ln)        # header
            out.append(lines[i+1])  # separator — both kept as-is
            i += 2
            while i < len(lines) and lines[i].startswith("|"):
                name = lines[i].strip().strip("|").split("|")[0].strip()
                st = disp.get(name)
                if st:
                    cyc = st["wd"] + st["atkCd"]
                    atks = 1 / cyc
                    r = math.floor(atks * 100 + 0.5) / 100
                    exact = abs(r * cyc - 1) < 1e-9
                    out.append(f"| {name} | {fmt2(cyc)} | {'~' if not exact else ''}{r:.2f} |")
                else:
                    out.append(ln)
                i += 1
            continue
        out.append(ln)
        i += 1
    text = "\n".join(out)
    return text + "\n" if src.endswith("\n") else text

def main():
    lines = DOC.read_text(encoding="utf-8").splitlines()
    stats = parse_base(lines)
    if not stats: print("no base-stat rows parsed from enemies.md"); sys.exit(1)
    src = GAME.read_text(encoding="utf-8")

    # locate the ETYPES block
    b0 = src.index("const ETYPES={")
    b1 = src.index("\n};", b0) + 3
    block = src[b0:b1]

    keys_in_code = set(re.findall(r"^  '?([\w-]+)'?:\s*\{", block, re.M))
    if keys_in_code != set(stats):
        print("ETYPES/doc key mismatch. code:", sorted(keys_in_code), "doc:", sorted(stats)); sys.exit(1)

    n = 0
    for key, st in stats.items():
        m = re.search(r"^  '?" + re.escape(key) + r"'?:\s*\{.*$", block, re.M)
        if not m: print("no ETYPES line for", key); sys.exit(1)
        line, ln0 = m.group(0), 0
        for f, v in st.items():
            if f == "xpExpr": continue  # patched into enemyXp(), not ETYPES
            if f == "dmg3" and v == 0: continue  # chaos field only exists for demons
            pat = FIELD_RE[f]
            rep = (r"\g<1>" + str(v) + r"\g<2>") if f == "name" else r"\g<1>" + fmt(v)
            line, cnt = pat.subn(rep, line, count=1)
            if cnt != 1:
                # minRange may be absent (only wraith doc row has it) -> append after range
                if f == "minRange":
                    line2, cnt = re.subn(r"((?<![A-Za-z])range:\s*" + NUM + r")",
                                         r"\g<1>,minRange:" + fmt(v), line, count=1)
                    if cnt == 1: line = line2; n += 1; continue
                # dmg3 may be absent (only the demon row has chaos) -> append after dmg2
                if f == "dmg3":
                    line2, cnt = re.subn(r"((?<![A-Za-z0-9])dmg2:\s*" + NUM + r")",
                                         r"\g<1>,dmg3:" + fmt(v), line, count=1)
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

    # derived 'Attack speed' table in the doc — regenerated from wd/atkCd, never hand-edited
    doc_text = "\n".join(lines)
    new_doc = regen_attack_table(doc_text, stats)
    if new_doc != doc_text:
        DOC.write_text(new_doc, encoding="utf-8")
        print("regenerated the derived attack-speed table in enemies.md")

    print(f"patched {n} ETYPES fields for {len(stats)} enemies + {len(stats)} XP formulas")

if __name__ == "__main__":
    main()
