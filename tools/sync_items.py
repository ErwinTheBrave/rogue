#!/usr/bin/env python3
"""sync_items.py - items.md is the SOURCE OF TRUTH for item stats.

Parses the item tables in items.md and rewrites the bonus-application
block inside rogue.html (the DOC_BONUS / DOC_WEAPON tables).
After editing items.md run:  python tools/sync_items.py

Stat notation understood (comma-separated tokens per item):
  22-30 dmg @ 1.5 spd        weapon base damage range + attack speed
  N armor / N block           armor points / flat damage block
  N% thorns | +N max hp | N vision (may be negative)
  +N max mana | +N mana/s regen | +N hp/s regen
  N% move speed | N% attack speed | N% damage | N% crit (mult|dmg) | N% lifesteal | N% evasion | N% magic power
  N magic armor | N% skill cd (percent form, e.g. -25% -> x0.75)
  xN knockback | xN dash cd | xN skill cd  (multipliers; both x and × accepted)
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent  # repo root — this script lives in tools/
DOC = ROOT / "items.md"
GAME = ROOT / "rogue.html"

NUM = r"([+-]?[\d.]+)"
PATTERNS = [
    (re.compile(NUM + r"\s*armor$", re.I),                "armor",   1,    int),
    (re.compile(NUM + r"\s*block$", re.I),                 "dr",      1,    int),
    (re.compile(NUM + r"%\s*thorns$", re.I),              "thorns",  0.01, None),
    (re.compile(r"\+?" + NUM + r"\s*max hp$", re.I),      "hp",      1,    int),
    (re.compile(NUM + r"\s*vision$", re.I),               "vis",     1,    None),
    (re.compile(r"\+?" + NUM + r"\s*max mana$", re.I),    "mmax",    1,    int),
    (re.compile(NUM + r"\s*mana/s regen$", re.I),         "mregen",  1,    None),
    (re.compile(NUM + r"\s*hp/s regen$", re.I),           "hregen",  1,    None),
    (re.compile(NUM + r"%\s*move s[pe]+d$", re.I),        "spd",     0.01, None),
    (re.compile(NUM + r"%\s*a(?:ttack|tack|tk) speed$", re.I),  "aspd",    0.01, None),
    (re.compile(NUM + r"%\s*dmg$", re.I),                 "dmgPct",  0.01, None),
    (re.compile(NUM + r"%\s*damage$", re.I),              "dmgPct",  0.01, None),
    (re.compile(NUM + r"%\s*crit dmg$", re.I),            "critDmg", 0.01, None),
    (re.compile(NUM + r"%\s*crit damage$", re.I),         "critDmg", 0.01, None),
    (re.compile(NUM + r"%\s*crit mult$", re.I),           "critDmg", 0.01, None),
    (re.compile(NUM + r"%\s*crit$", re.I),                "crit",    0.01, None),
    (re.compile(NUM + r"%\s*lifesteal$", re.I),           "ls",      0.01, None),
    (re.compile(NUM + r"%\s*evasion$", re.I),             "eva",     0.01, None),
    (re.compile(NUM + r"\s*armor pierce$", re.I),         "apierce", 1,    int),
    (re.compile(NUM + r"\s*magic armor$", re.I),           "marmor",  1,    int),
    (re.compile(NUM + r"%\s*magi[c]? power$", re.I),       "mpow",    0.01, None),
    (re.compile(NUM + r"%\s*skill cd$", re.I),             "skCdPct", 0.01, None),
    (re.compile(NUM + r"%\s*aoe$", re.I),                 "aoe",     0.01, None),
    (re.compile(NUM + r"\s*luck$", re.I),                 "luck",    1,    int),
    (re.compile(r"[x\u00d7]" + NUM + r"\s*knockback$", re.I), "kb",     1,    None),
    (re.compile(r"[x\u00d7]" + NUM + r"\s*dash cd$", re.I),   "dashCd",   1,    None),
    (re.compile(r"[x\u00d7]" + NUM + r"\s*skill cd$", re.I),  "skillCd",  1,    None),
]
ICON_CELL = r"(?:(?:<img[^>]*>)\s*\|\s*)?"  # optional leading icon cell (own column)
ROW = re.compile(r"^\|\s*" + ICON_CELL + r"\*\*(.+?)\*\*\s*\|\s*`(\w+)`\s*\|\s*(\w+)\s*\|\s*(.+?)\s*\|\s*(\d+)\s*g\s*\|\s*(.*?)\s*\|\s*$")
SLOT = re.compile(r"^## .*\(`(\w+)`\)")
BASE = re.compile(r"([\d.]+)\s*[\u2013\u2014-]\s*([\d.]+)\s*dmg(?:\s*\+\s*([\d.]+)\s*[\u2013\u2014-]\s*([\d.]+)\s*magic dmg)?\s*@\s*([\d.]+)\s*spd", re.I)

def fmt(v):
    if v is None: return "0"
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return s if s not in ("", "-0") else "0"

def main():
    lines = DOC.read_text(encoding="utf-8").splitlines()
    slot = None
    bonus, weapons, unknown, ids, prices, descs = {}, {}, [], [], {}, {}
    for ln in lines:
        m = SLOT.match(ln)
        if m:
            slot = m.group(1); continue
        m = ROW.match(ln)
        if not (m and slot): continue
        name, iid, rarity, stats, price, desc = m.groups()
        ids.append(iid)
        b = {}
        base = BASE.search(stats)
        if base:
            weapons[iid] = [float(base.group(1)), float(base.group(2)), float(base.group(5))]
            if base.group(3): weapons[iid] += [float(base.group(3)), float(base.group(4))]  # +N-M magic dmg
            stats = stats[base.end():]
        for tok in (t.strip() for t in stats.split(",")):
            if not tok or tok.upper().startswith("DPS"): continue
            for pat, field, mult, cast in PATTERNS:
                mm = pat.fullmatch(tok)
                if mm:
                    v = float(mm.group(1)) * mult
                    b[field] = cast(v) if cast else round(v, 4)
                    break
            else:
                unknown.append((iid, tok))
        if "skCdPct" in b: b["skillCd"] = round(1 + b.pop("skCdPct"), 4)  # "-25% skill cd" -> x0.75
        if b: bonus[iid] = b
        prices[iid] = int(price)
        descs[iid] = desc
    if unknown:
        print("UNPARSED TOKENS:"); [print(" ", i, repr(t)) for i, t in unknown]; sys.exit(1)
    if len(ids) != len(set(ids)):
        print("DUPLICATE ids in items.md"); sys.exit(1)
    if len(prices) != len(ids):
        print("MISSING prices in items.md (Price column required on every row)"); sys.exit(1)
    if len(descs) != len(ids) or any(not d for d in descs.values()):
        print("MISSING descriptions in items.md (Description column required on every row)"); sys.exit(1)
    print(f"parsed {len(ids)} items, {len(weapons)} weapon bases, {sum(len(v) for v in bonus.values())} bonus fields, {len(prices)} prices")

    def jsobj(d):
        out = []
        for k, v in d.items():
            out.append(f"{k}:{"{" if False else ""}")
        return out
    # build DOC_BONUS / DOC_WEAPON js
    def bonustojs(d):
        parts = []
        for iid in sorted(d):
            fstr = ",".join(f"{k}:{fmt(v)}" for k, v in sorted(d[iid].items()))
            parts.append(f"{iid}:{{{fstr}}}")
        return "{\n  " + ",\n  ".join(parts) + "\n}"
    def wepstojs(d):
        return "{\n  " + ",\n  ".join(f"{i}:[{','.join(fmt(x) for x in w)}]" for i, w in sorted(d.items())) + "\n}"
    def pricestojs(d):
        return "{\n  " + ",\n  ".join(f"{i}:{p}" for i, p in sorted(d.items())) + "\n}"
    def descstojs(d):
        esc = lambda t: t.replace("\\", "\\\\").replace('"', '\\"')
        return "{\n  " + ",\n  ".join(f'{i}:"{esc(t)}"' for i, t in sorted(d.items())) + "\n}"

    new_block = (
        "  /* ===== Item bonuses: items.md is the SOURCE OF TRUTH =====\n"
        "     Generated from items.md by sync_items.py - edit the document, then run:\n"
        "       python tools/sync_items.py\n"
        "     Do not hand-edit DOC_BONUS/DOC_WEAPON/DOC_PRICE/DOC_DESC; hand-rolled literals\n"
        "     in ITEMS may carry stale bonuses and are wiped at load below. */\n"
        "  const BONUS_FIELDS=['hp','dr','armor','crit','ls','spd','aspd','dmgPct','thorns',"
        "'invuln','vis','kb','dashCd','skillCd','eva','hregen','mregen','mmax','critDmg','apierce','marmor','mpow','aoe','luck'];\n"
        f"  const DOC_BONUS={bonustojs(bonus)};\n"
        f"  const DOC_WEAPON={wepstojs(weapons)};\n"
        f"  const DOC_PRICE={pricestojs(prices)};\n"
        f"  const DOC_DESC={descstojs(descs)};\n"
        "  for(const id in ITEMS){\n"
        "    const it=ITEMS[id];\n"
        "    for(const k of BONUS_FIELDS)delete it[k]; /* wipe stale hand-rolled bonuses */\n"
        "    const b=DOC_BONUS[id];if(b)Object.assign(it,b);\n"
        "    const w=DOC_WEAPON[id];if(w){it.dmg=[w[0],w[1]];it.atkSpd=w[2];if(w.length>3)it.mdmg=[w[3],w[4]];}\n"
        "    const p=DOC_PRICE[id];if(p!==undefined)it.price=p; /* price is an item property (items.md) */\n"
        "    const dsc=DOC_DESC[id];if(dsc)it.desc=dsc; /* hover description (items.md) */\n"
        "  }"
    )

    src = GAME.read_text(encoding="utf-8")
    # idempotent: replace our generated block if present, else the old rework pass
    try:
        start = src.index("  /* ===== Item bonuses: items.md is the SOURCE OF TRUTH")
        endmark = "const w=DOC_WEAPON[id];if(w){it.dmg=[w[0],w[1]];it.atkSpd=w[2];if(w.length>3)it.mdmg=[w[3],w[4]];}\n"
    except ValueError:
        start = src.index("  const POOL={")
        endmark = "else it[f]=+(neg?-v:v).toFixed(3);\n    }\n  }"
    # endmark tolerant: the closing "  }" may not directly follow (extra lines, e.g. DOC_PRICE)
    if endmark + "  }" in src[start:]:
        i = src.index(endmark + "  }", start)
        end = i + len(endmark + "  }")
    else:
        i = src.index(endmark, start)
        end = src.index("\n  }", i) + len("\n  }")
    src = src[:start] + new_block + src[end:]
    GAME.write_text(src, encoding="utf-8")
    print("rogue.html patched: old rework pass replaced with items.md tables")

if __name__ == "__main__":
    main()
