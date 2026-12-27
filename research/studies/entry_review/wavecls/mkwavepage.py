# 12/27: the summary page「波の位置の振り分け」from the markdown tables (wave_ownopp first, then wave_target). Output: argv[1].
import html, sys, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results')
def conv(md, lvl):
    body = []; tbl = []
    def flush():
        nonlocal tbl
        if not tbl: return
        rows = [r.strip().strip('|').split('|') for r in tbl if not r.startswith('|---')]
        h = '<div class="tw"><table><thead><tr>' + ''.join(f'<th>{html.escape(c.strip())}</th>' for c in rows[0]) + '</tr></thead><tbody>'
        for r in rows[1:]:
            cls = ' class="bad"' if '悪い' in r[-1] else (' class="good"' if '良い' in r[-1] else '')
            few = ' few' if '*' in ''.join(r) else ''
            h += f'<tr{cls}>' + ''.join(f'<td class="c{few}">{html.escape(c.strip().replace("**", ""))}</td>' for c in r) + '</tr>'
        body.append(h + '</tbody></table></div>'); tbl = []
    for l in md.split('\n'):
        if l.startswith('|'): tbl.append(l); continue
        flush()
        if l.startswith('# '): body.append(f'<h{lvl}>{html.escape(l[2:])}</h{lvl}>')
        elif l.startswith('## '): body.append(f'<h{lvl + 1}>{html.escape(l[3:])}</h{lvl + 1}>')
        elif l.strip(): body.append(f'<p class="note">{html.escape(l)}</p>')
    flush(); return ''.join(body)
summary = open(os.path.join(R, 'wave_summary.html')).read()
A = conv(open(os.path.join(R, 'wave_ownopp_wide_ld.md')).read(), 2); B = conv(open(os.path.join(R, 'wave_target_wide_ld.md')).read(), 2)
page = f'''<title>波の位置の振り分け</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>
:root{{--bg:#f7f8fa;--fg:#1b2230;--mut:#5b6577;--line:#d9dee7;--card:#fff;--bad:#fde8e8;--badt:#9b1c1c;--good:#e3f5ea;--goodt:#166534}}
@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]){{--bg:#0f141c;--fg:#e6eaf0;--mut:#98a2b3;--line:#2a3342;--card:#161d28;--bad:#3a1d22;--badt:#fca5a5;--good:#15301f;--goodt:#86efac;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#0f141c;--fg:#e6eaf0;--mut:#98a2b3;--line:#2a3342;--card:#161d28;--bad:#3a1d22;--badt:#fca5a5;--good:#15301f;--goodt:#86efac;color-scheme:dark}}
body{{background:var(--bg);color:var(--fg);font:15px/1.6 system-ui,"Hiragino Sans","Noto Sans JP",sans-serif;padding-block:24px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}}
main{{max-width:860px;margin:0 auto;display:flex;flex-direction:column;gap:12px}}
h1{{font-size:22px;margin:0;text-wrap:balance}} h2{{font-size:18px;margin:22px 0 4px;text-wrap:balance}} h3{{font-size:16px;margin:16px 0 4px}}
.note{{color:var(--mut);margin:0;font-size:13px}}
.sum{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:4px 16px}} .sum ul{{padding-left:18px}}
.tw{{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:10px}}
table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:14px}}
th,td{{padding:5px 10px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}} th:first-child,td:first-child,th:nth-child(2),td:nth-child(2){{text-align:left}}
th{{color:var(--mut);font-weight:600}}
tr.bad td{{background:var(--bad);color:var(--badt)}} tr.good td{{background:var(--good);color:var(--goodt)}}
td.few{{opacity:.55}}
details{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 14px}} summary{{cursor:pointer;font-weight:600}}
</style>
<main><h1>波の位置の振り分け（EURUSD 20 年・2114 件）</h1>{summary}{A}<details><summary>前の表：狙う波だけで分けた表（日足 × 4H × 1時間 を含む）</summary>{B}</details></main>'''
open(sys.argv[1], 'w').write(page); print(len(page))
