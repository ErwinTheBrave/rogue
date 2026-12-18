import pathlib
from playwright.sync_api import sync_playwright

url = (pathlib.Path(__file__).parent.parent / 'rogue.html').as_uri()
checks = []
def chk(name, cond): checks.append((name, bool(cond)))

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width':1280,'height':720})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url)
    pg.wait_for_timeout(1200)
    pg.evaluate("startGame&&startGame()")
    pg.wait_for_timeout(500)

    res = pg.evaluate("""() => {
      const out = {};
      // build the bestiary (ARMOR rows are .stt targets with data-tip)
      showEnemyStats();
      const rows = [...document.querySelectorAll('#swPanel .stt')];
      out.rows = rows.length;
      const tip = document.getElementById('stTip');
      const disp = () => tip.style.display;
      const fire = (el, type, rel) =>
        el.dispatchEvent(new MouseEvent(type, {bubbles: true, relatedTarget: rel || null}));

      const row = rows[0], child = row.querySelector('b') || row.querySelector('span') || row;

      // 1) hovering the row shows the tooltip
      fire(child, 'mouseover');
      out.shownOnHover = disp() === 'block';

      // 2) THE BUG: leave via a CHILD of the row -> tooltip must hide
      fire(child, 'mouseout', document.body);
      out.hiddenAfterChildLeave = disp() === 'none';

      // 3) leaving via the row itself must also hide
      fire(row, 'mouseover');
      fire(row, 'mouseout', document.body);
      out.hiddenAfterRowLeave = disp() === 'none';

      // 4) moving between two rows switches the tooltip (does not just hide)
      if(rows.length > 1){
        fire(rows[0], 'mouseover');
        fire(rows[1], 'mouseover', rows[0]);
        fire(rows[0], 'mouseout', rows[1]);
        out.switchShown = disp() === 'block';
        fire(rows[1], 'mouseout', document.body);
        out.hiddenAfterSwitch = disp() === 'none';
      }
      return out;
    }""")

    chk('bestiary has .stt tooltip rows', res.get('rows', 0) > 0)
    chk('hover shows tooltip', res.get('shownOnHover'))
    chk('leaving via child element hides tooltip (the bug)', res.get('hiddenAfterChildLeave'))
    chk('leaving via row itself hides tooltip', res.get('hiddenAfterRowLeave'))
    chk('moving between rows keeps a tooltip visible', res.get('switchShown'))
    chk('tooltip hidden after leaving the second row', res.get('hiddenAfterSwitch'))
    chk('no page errors', not errs)
    if errs: print('page errors:', errs[:3])

fails = 0
for name, ok in checks:
    print(('PASS' if ok else 'FAIL'), '-', name)
    fails += (not ok)
print('\n%d/%d passed' % (len(checks)-fails, len(checks)))
raise SystemExit(1 if fails else 0)