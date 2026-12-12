# verify chest skill rolls: dup chance ~35% when unknowns exist, 100% skillup when all known
from playwright.sync_api import sync_playwright
import pathlib
url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url)
    pg.wait_for_timeout(600)
    pg.mouse.click(480, 320)  # start screen click
    pg.wait_for_timeout(400)
    res = pg.evaluate("""() => {
      const out = {};
      // seed known skills
      player.skillOrder = ['whirl']; // pretend one known skill
      const all = Object.keys(SKILLS);
      // case A: some unknowns exist -> dup ~35%
      let dup = 0, N = 4000, skillKind = 0;
      // isolate skill-kind rolls: call internals only when kind==='skill'
      // easier: monkey-roll using the same constants by calling rollChestDrop many times and filtering items is noisy;
      // instead directly test by temporarily stubbing INV_SLOTS? No — just count skill-type drops and their dup ratio.
      for (let i = 0; i < N; i++) {
        const d = rollChestDrop();
        if (d.type === 'skill') skillKind++;
        if (d.type === 'skill' || d.type === 'skillup') {
          if (d.type === 'skillup') dup++;
        }
      }
      out.caseA = { skillRolls: skillKind, dup: dup, dupRatio: (dup + skillKind) ? dup / (dup + skillKind) : null };
      // case B: all skills known -> always skillup
      player.skillOrder = all.slice();
      let ups = 0, news = 0;
      for (let i = 0; i < 500; i++) {
        const d = rollChestDrop();
        if (d.type === 'skillup') ups++;
        if (d.type === 'skill') news++;
      }
      out.caseB = { skillups: ups, news: news };
      // case C: none known -> always new
      player.skillOrder = [];
      let ups2 = 0, news2 = 0;
      for (let i = 0; i < 500; i++) {
        const d = rollChestDrop();
        if (d.type === 'skillup') ups2++;
        if (d.type === 'skill') news2++;
      }
      out.caseC = { skillups: ups2, news: news2 };
      return out;
    }""")
    print(res)
    print('page errors:', errs)
    b.close()
