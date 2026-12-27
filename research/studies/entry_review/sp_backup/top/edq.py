import re
p = '/tmp/claude-0/s/784052288241/scratchpad/review/index.html'
s = open(p).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
rep("""document.querySelectorAll('#lookQ button').forEach(b => b.onclick = () => { const n = $('lookNote'); n.value = b.dataset.q + (n.value && !/^(効いてる|いらない|直す：)/.test(n.value) ? ' ' + n.value : n.value.replace(/^(効いてる|いらない|直す：)\\s*/, '')); n.oninput(); if (b.dataset.q === '直す：') n.focus(); });""",
"""const QA = {ln: ['効いてる', 'いらない', '直す：'], u: ['点が違う：', '時間足が違う：', '自動に出ていない：', '自動の方が正しい']};
function lookQ(x) { const set = x && x.ln ? (x.id.includes('-U') ? QA.u : QA.ln) : null; $('lookQ').hidden = !set; if (!set) return;
  $('lookQ').innerHTML = set.map(q => '<button data-q="' + q + '">' + q.replace('：', '') + '</button>').join('');
  $('lookQ').querySelectorAll('button').forEach(b => b.onclick = () => { const n = $('lookNote'), all = QA.ln.concat(QA.u), cut = v => { for (const a of all) if (v.startsWith(a)) return v.slice(a.length).trim(); return v; };
    n.value = b.dataset.q + (b.dataset.q.endsWith('：') ? '' : ' ') + cut(n.value); n.oninput(); if (b.dataset.q.endsWith('：')) n.focus(); }); }""")
rep("  $('lookQ').hidden = !x.ln; if (document", "  lookQ(x); if (document")
open(p, 'w').write(s)
open('/tmp/claude-0/s/784052288241/scratchpad/chk.js', 'w').write('\n;\n'.join(x for x in re.findall(r'<script[^>]*>(.*?)</script>', s, re.S) if x.strip()))
print('ok')
