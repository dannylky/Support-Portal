import json, os, re, shutil, html, datetime

SITE = os.path.expanduser('~/workspace/support-portal-site')
GOAL = os.path.expanduser('~/workspace/goals/shekmun-campus-auto-patrol-report')
DATA = os.path.join(SITE, 'daily-data', 'entries.json')

WD_EN = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
WD_ZH = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
MON_EN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

def inline(s):
    s = html.escape(s)
    codes = []
    def stash(m):
        codes.append(m.group(1))
        return '\x00%d\x00' % (len(codes) - 1)
    s = re.sub(r'`([^`]+)`', stash, s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\*([^*\n]+)\*', r'<em>\1</em>', s)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', r'<a href="\2">\1</a>', s)
    for i, c in enumerate(codes):
        s = s.replace('\x00%d\x00' % i, '<code>%s</code>' % c)
    return s

def md_to_html(md):
    lines = md.split('\n')
    out = []
    i = 0
    n = len(lines)
    while i < n:
        ln = lines[i]
        if ln.strip().startswith('|') and i + 1 < n and re.match(r'^\s*\|[\s:|-]+\|\s*$', lines[i + 1]):
            head = [c.strip() for c in ln.strip().strip('|').split('|')]
            out.append('<table><tr>' + ''.join('<th>%s</th>' % inline(c) for c in head) + '</tr>')
            i += 2
            while i < n and lines[i].strip().startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                out.append('<tr>' + ''.join('<td>%s</td>' % inline(c) for c in cells) + '</tr>')
                i += 1
            out.append('</table>')
            continue
        m = re.match(r'^(#{1,4})\s+(.*)$', ln)
        if m:
            lvl = len(m.group(1))
            out.append('<h%d>%s</h%d>' % (lvl, inline(m.group(2)), lvl))
            i += 1
            continue
        if re.match(r'^\s*(-{3,}|_{3,})\s*$', ln):
            out.append('<hr>')
            i += 1
            continue
        if re.match(r'^\s*[-*]\s+', ln):
            out.append('<ul>')
            while i < n and re.match(r'^\s*[-*]\s+', lines[i]):
                item = re.sub(r'^\s*[-*]\s+', '', lines[i])
                out.append('<li>%s</li>' % inline(item))
                i += 1
            out.append('</ul>')
            continue
        if re.match(r'^\s*\d+[.)]\s+', ln):
            out.append('<ol>')
            while i < n and re.match(r'^\s*\d+[.)]\s+', lines[i]):
                item = re.sub(r'^\s*\d+[.)]\s+', '', lines[i])
                out.append('<li>%s</li>' % inline(item))
                i += 1
            out.append('</ol>')
            continue
        if ln.strip() == '':
            i += 1
            continue
        para = [ln.strip()]
        i += 1
        while i < n and lines[i].strip() != '' and not re.match(r'^(#{1,4})\s', lines[i]) and not re.match(r'^\s*[-*]\s+', lines[i]) and not re.match(r'^\s*\d+[.)]\s+', lines[i]) and not lines[i].strip().startswith('|'):
            para.append(lines[i].strip())
            i += 1
        out.append('<p>%s</p>' % inline(' '.join(para)))
    return '\n'.join(out)

PAGE_CSS = """body{font-family:"Segoe UI",system-ui,-apple-system,"Microsoft JhengHei",sans-serif;margin:0;background:#f1f5f9;color:#0f172a}
.hero{background:linear-gradient(120deg,#0f172a,#1e1b4b 55%,#155e75);color:#fff;padding:36px 20px 26px}
.wrap{max-width:1000px;margin:0 auto;padding:0 20px}
.hero h1{margin:0 0 8px;font-size:28px;letter-spacing:-.02em}
.hero .sub{opacity:.88;line-height:1.6;max-width:860px}
.hero a{color:#a5f3fc}
.meta{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}
.meta span{background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.3);padding:4px 12px;border-radius:999px;font-size:13px;font-weight:600}
.meta span.ver{background:#facc15;color:#0f172a;border-color:#facc15;font-weight:800}
.meta span.langsw{background:none;border:none;padding:0;display:flex;gap:6px;margin-left:auto}
.langsw a{color:#fff;text-decoration:none;background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.35);padding:4px 13px;border-radius:999px;font-size:13px;font-weight:700}
.langsw a.on{background:#facc15;color:#0f172a;border-color:#facc15}
.doc{background:#fff;border:1px solid #e2e8f0;border-radius:16px;padding:26px 28px;margin:18px 0 40px;box-shadow:0 6px 18px rgba(15,23,42,.04)}
.doc h1{font-size:23px;margin:4px 0 12px}
.doc h2{font-size:19px;margin:22px 0 8px;color:#1e1b4b}
.doc h3{font-size:16px;margin:18px 0 6px}
.doc p{line-height:1.7;color:#1f2937;margin:8px 0}
.doc ul,.doc ol{line-height:1.75;color:#1f2937;margin:8px 0 8px 20px;padding:0}
.doc li{margin:4px 0}
table{width:100%;border-collapse:collapse;font-size:13.5px;margin:10px 0}
th,td{border-bottom:1px solid #e2e8f0;padding:7px 9px;text-align:left;vertical-align:top;line-height:1.5}
th{background:#f8fafc;color:#475569}
code{background:#f1f5f9;border:1px solid #e2e8f0;border-radius:6px;padding:1px 6px;font-size:12.5px;word-break:break-all}
hr{border:none;border-top:1px solid #e2e8f0;margin:18px 0}
.doc a{color:#3730a3}"""

def summary_page(entry, zh=False):
    d = entry['date']
    dt = datetime.date.fromisoformat(d)
    md_path = os.path.join(GOAL, 'hidden_files', 'avoip-log-capture', d + '-2200', 'DAILY-SUMMARY.md')
    body = md_to_html(open(md_path, encoding='utf-8').read())
    wd = '%s · %s' % (WD_EN[dt.weekday()], WD_ZH[dt.weekday()])
    if zh:
        hero_h1 = '📋 全日總結 — %s' % d
        hero_sub = '石門校園日終 AVoIP 總結，由 22:00 日誌擷取整合：全日八個擷取輪次的合併時間線、各問題狀態，以及唯讀的 16 部交換機交叉檢查。本頁為繁體中文版；英文版為同日的視覺儀表板報告。 <a href="shekmun-daily-reports.html">← 全部每日報告</a> · <a href="remote-campus.html">Remote Campus</a>'
        meta_third = '<span>繁體中文版</span>'
        langsw = '<span class="langsw"><a href="daily-%s.html">English</a><a class="on" href="daily-%s-zh.html">繁體中文</a></span>' % (d, d)
        suffix = '-zh'
    else:
        hero_h1 = '📋 Daily Summary — %s' % d
        hero_sub = 'Day-end AVoIP summary for ShekMun Campus （石門校園全日總結）, consolidated by the 22:00 log-capture run: merged timeline of the day\'s eight capture rounds, per-issue status, and the read-only 16-switch cross-check. <a href="shekmun-daily-reports.html">← All daily reports</a> · <a href="remote-campus.html">Remote Campus</a>'
        meta_third = '<span>Text summary edition</span>'
        langsw = ''
        suffix = ''
    page = """<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Daily Summary %s · ShekMun Campus · Support Portal</title>
<style>%s</style>
</head>
<body>
<header class="hero"><div class="wrap">
<h1>%s</h1>
<div class="sub">%s</div>
<div class="meta"><span class="ver">%s</span><span>%s</span>%s%s</div>
</div></header>
<main class="wrap"><div class="doc">
%s
</div></main>
<script>(function(){var rows=[].slice.call(document.querySelectorAll('.list .row'));var q=document.getElementById('drQ');var cnt=document.getElementById('drCount');var none=document.getElementById('drNone');var M='all',T='all';function apply(){var s=(q.value||'').toLowerCase();var n=0;rows.forEach(function(r){var ok=(!s||r.textContent.toLowerCase().indexOf(s)>-1)&&(M==='all'||r.getAttribute('data-month')===M)&&(T==='all'||r.getAttribute('data-type')===T);r.style.display=ok?'':'none';if(ok)n++;});cnt.textContent='Showing '+n+' of '+rows.length+' days';none.style.display=n?'none':'';}document.querySelectorAll('[data-m]').forEach(function(b){b.addEventListener('click',function(){M=b.getAttribute('data-m');document.querySelectorAll('[data-m]').forEach(function(x){x.classList.toggle('on',x===b)});apply();});});document.querySelectorAll('[data-t]').forEach(function(b){b.addEventListener('click',function(){T=b.getAttribute('data-t');document.querySelectorAll('[data-t]').forEach(function(x){x.classList.toggle('on',x===b)});apply();});});q.addEventListener('input',apply);apply();})();</script>
</body>
</html>
""" % (d, PAGE_CSS, hero_h1, hero_sub, d, wd, meta_third, langsw, body)
    out = os.path.join(SITE, 'daily-%s%s.html' % (d, suffix))
    if 'SPNAV1' not in page:
        if suffix:
            page = page.replace('<body>', '<body>\n' + _spnav_block('zh', 'remote', 'daily-%s.html' % d), 1)
        else:
            page = page.replace('<body>', '<body>\n' + _spnav_block('en', 'remote', 'daily-%s-zh.html' % d), 1)
    open(out, 'w', encoding='utf-8').write(page)
    return out

def inject_switch(path, date, on='en'):
    txt = open(path, encoding='utf-8').read()
    if 'SPNAV1' not in txt:
        if on == 'zh':
            _nav = _spnav_block('zh', 'remote', 'daily-%s.html' % date)
        else:
            _nav = _spnav_block('en', 'remote', 'daily-%s-zh.html' % date)
        _m = re.search(r'<body[^>]*>', txt, flags=re.I)
        if _m:
            txt = txt[:_m.end()] + '\n' + _nav + txt[_m.end():]
        else:
            txt = _nav + txt
    if 'langfab' in txt:
        open(path, 'w', encoding='utf-8').write(txt)
        return
    en_on = ' class="on"' if on == 'en' else ''
    zh_on = ' class="on"' if on == 'zh' else ''
    snippet = """<style>.langfab{position:fixed;right:16px;bottom:16px;z-index:999;display:flex;gap:6px;background:rgba(15,23,42,.88);padding:6px;border-radius:999px;box-shadow:0 8px 22px rgba(15,23,42,.35)}.langfab a{color:#fff;text-decoration:none;padding:5px 14px;border-radius:999px;font:700 13px "Segoe UI",system-ui,sans-serif}.langfab a.on{background:#facc15;color:#0f172a}</style>
<div class="langfab"><a%s href="daily-%s.html">English</a><a%s href="daily-%s-zh.html">繁體中文</a></div>
""" % (en_on, date, zh_on, date)
    idx = txt.lower().rfind('</body>')
    if idx >= 0:
        txt = txt[:idx] + snippet + txt[idx:]
    else:
        txt = txt + snippet
    open(path, 'w', encoding='utf-8').write(txt)

# --- SPNAV site-wide navigation (added 2026-11-14; wrappers over spnav_lib) ---
import sys as _spnav_sys, os as _spnav_os
_spnav_sys.path.insert(0, _spnav_os.path.join(_spnav_os.path.dirname(_spnav_os.path.abspath(__file__)), '..'))
from spnav_lib import inject_file as _spnav_into_file, inject_html as _spnav_into_text, nav_html as _spnav_nav, style_html as _spnav_style, script_html as _spnav_script, block_html as _spnav_block_html


def _spnav_block(lang, section, counterpart, cp=True):
    return _spnav_block_html(lang, section, counterpart, cp, True)



def main():
    entries = json.load(open(DATA, encoding='utf-8'))
    entries.sort(key=lambda e: e['date'], reverse=True)
    built = []
    for e in entries:
        d = e['date']
        if e['type'] == 'dashboard':
            src = os.path.join(GOAL, 'files', 'ShekMun-AVoIP-Daily-Report-%s.html' % d)
            dst = os.path.join(SITE, 'daily-%s.html' % d)
            shutil.copyfile(src, dst)
            built.append(dst)
            if e.get('zh'):
                inject_switch(dst, d)
                zh_src = os.path.join(GOAL, 'files', 'ShekMun-AVoIP-Daily-Report-%s-zh.html' % d)
                if os.path.exists(zh_src):
                    zdst = os.path.join(SITE, 'daily-%s-zh.html' % d)
                    shutil.copyfile(zh_src, zdst)
                    inject_switch(zdst, d, on='zh')
                    built.append(zdst)
                else:
                    built.append(summary_page(e, zh=True))
        else:
            built.append(summary_page(e))
    rows = []
    rows_zh = []
    for e in entries:
        d = e['date']
        dt = datetime.date.fromisoformat(d)
        badge = '<span class="badge dash">FULL DASHBOARD</span>' if e['type'] == 'dashboard' else '<span class="badge txt">TEXT SUMMARY</span>'
        if e.get('zh'):
            go = '<a class="go" href="daily-%s.html">English →</a><a class="go" href="daily-%s-zh.html">繁體中文 →</a>' % (d, d)
        else:
            go = '<a class="go" href="daily-%s.html">Open →</a>' % d
        rows.append("""<div class="row" data-month="%s" data-type="%s">
<a class="rlink" href="daily-%s.html">
<div class="dblock"><div class="dd">%s</div><div class="dm">%s %s</div></div>
<div class="dmain"><div class="dtop"><span class="dwd">%s · %s</span>%s</div><div class="dhead">%s</div></div></a>
<div class="dgo">%s</div></div>""" % (dt.strftime('%Y-%m'), e['type'], d, dt.day, MON_EN[dt.month - 1], dt.year, WD_EN[dt.weekday()], WD_ZH[dt.weekday()], badge, html.escape(e['headline']), go))
        badge_zh = '<span class="badge dash">完整儀表板</span>' if e['type'] == 'dashboard' else '<span class="badge txt">文字總結</span>'
        if e.get('zh'):
            go_zh = '<a class="go" href="daily-%s-zh.html">繁體中文 →</a><a class="go" href="daily-%s.html">English →</a>' % (d, d)
            main_link = 'daily-%s-zh.html' % d
        else:
            go_zh = '<a class="go" href="daily-%s.html">開啟 →</a>' % d
            main_link = 'daily-%s.html' % d
        rows_zh.append("""<div class="row" data-month="%s" data-type="%s">
<a class="rlink" href="%s">
<div class="dblock"><div class="dd">%s</div><div class="dm">%s %s</div></div>
<div class="dmain"><div class="dtop"><span class="dwd">%s · %s</span>%s</div><div class="dhead">%s</div></div></a>
<div class="dgo">%s</div></div>""" % (dt.strftime('%Y-%m'), e['type'], main_link, dt.day, MON_EN[dt.month - 1], dt.year, WD_ZH[dt.weekday()], WD_EN[dt.weekday()], badge_zh, html.escape(e['headline']), go_zh))
    ndash = sum(1 for e in entries if e['type'] == 'dashboard')
    tpl = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Daily Summary Reports · ShekMun Campus · Support Portal</title>
<style>
body{font-family:"Segoe UI",system-ui,-apple-system,"Microsoft JhengHei",sans-serif;margin:0;background:#f1f5f9;color:#0f172a}
.hero{background:linear-gradient(120deg,#0f172a,#1e1b4b 55%,#155e75);color:#fff;padding:38px 20px 28px}
.wrap{max-width:1000px;margin:0 auto;padding:0 20px}
.hero h1{margin:0 0 8px;font-size:29px;letter-spacing:-.02em}
.hero .sub{opacity:.88;line-height:1.6;max-width:880px}
.hero a{color:#a5f3fc}
.meta{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}
.meta span{background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.3);padding:4px 12px;border-radius:999px;font-size:13px;font-weight:600}
.meta span.ver{background:#facc15;color:#0f172a;border-color:#facc15;font-weight:800}
.meta span.langsw{background:none;border:none;padding:0;display:flex;gap:6px;margin-left:auto}
.langsw a{color:#fff;text-decoration:none;background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.35);padding:4px 13px;border-radius:999px;font-size:13px;font-weight:700}
.langsw a.on{background:#facc15;color:#0f172a;border-color:#facc15}
.list{padding:18px 0 44px;display:flex;flex-direction:column;gap:10px}
.row{display:flex;gap:16px;align-items:center;background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:14px 18px;box-shadow:0 4px 14px rgba(15,23,42,.04)}
.row:hover{border-color:#a5b4fc}
.rlink{display:flex;gap:16px;align-items:center;flex:1;min-width:0;text-decoration:none;color:inherit}
.dgo{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.go{font-size:12.5px;font-weight:800;color:#3730a3;background:#eef2ff;border:1px solid #c7d2fe;padding:5px 11px;border-radius:999px;text-decoration:none;white-space:nowrap}
.go:hover{background:#e0e7ff}
.dblock{text-align:center;min-width:64px;background:#eef2ff;border:1px solid #c7d2fe;border-radius:12px;padding:8px 6px}
.dblock .dd{font-size:24px;font-weight:800;color:#1e1b4b;line-height:1}
.dblock .dm{font-size:11.5px;font-weight:700;color:#6366f1;margin-top:3px}
.dmain{flex:1;min-width:0}
.dtop{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.dwd{font-size:12.5px;font-weight:700;color:#64748b;letter-spacing:.03em}
.badge{font-size:10.5px;font-weight:800;letter-spacing:.05em;padding:2px 9px;border-radius:999px}
.badge.dash{background:#dcfce7;color:#166534;border:1px solid #bbf7d0}
.badge.txt{background:#fef9c3;color:#854d0e;border:1px solid #fde68a}
.dhead{margin-top:5px;line-height:1.55;color:#1f2937;font-size:14.5px}
.dgo{font-weight:800;color:#3730a3;white-space:nowrap}
.filterbar{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:14px 18px;margin:18px 0 4px;box-shadow:0 4px 14px rgba(15,23,42,.04)}.filterbar input{width:100%;box-sizing:border-box;padding:9px 13px;border:1px solid #cbd5e1;border-radius:10px;font-size:14.5px;font-family:inherit}.frow{display:flex;gap:7px;flex-wrap:wrap;align-items:center;margin-top:10px}.flab{font-size:12.5px;font-weight:800;color:#64748b;letter-spacing:.04em}.fbtn{font-family:inherit;font-size:12.5px;font-weight:700;padding:5px 12px;border-radius:999px;border:1px solid #c7d2fe;background:#eef2ff;color:#3730a3;cursor:pointer}.fbtn.on{background:#3730a3;color:#fff;border-color:#3730a3}.drcount{margin-top:10px;font-size:13px;color:#64748b;font-weight:600}.drnone{background:#fff;border:1px dashed #cbd5e1;border-radius:14px;padding:18px;text-align:center;color:#64748b;margin-top:10px}
.covstrip{background:#eef2ff;border:1px solid #c7d2fe;color:#3730a3;border-radius:12px;padding:10px 16px;margin:18px 0 0;font-size:13.5px;font-weight:600}
.foot{color:#64748b;font-size:13px;line-height:1.6;padding:0 0 40px}
</style>
</head>
<body>
<header class="hero"><div class="wrap">
<h1>📋 ShekMun Campus — Daily Summary Reports</h1>
<div class="sub">The day-end AVoIP summary for every operating day, kept here as a permanent archive. Each entry consolidates the day's eight log-capture rounds (08:00–22:00) into one report: merged event timeline, per-issue status, and the read-only 16-switch cross-check. New days are added automatically each night after the 22:00 consolidation run. <a href="remote-campus.html">← Remote Campus</a> · <a href="shekmun-campus.html">SOP</a> · <a href="shekmun-case-handling.html">Case Handling</a></div>
<div class="meta"><span class="ver">__NDAYS__ days archived</span><span>__NDASH__ full dashboards</span><span>Operating days: Mon–Sat</span><span>All times HKT</span><span class="langsw"><a class="on" href="shekmun-daily-reports.html">English</a><a href="shekmun-daily-reports-zh.html">繁體中文</a></span></div>
</div></header>
<main class="wrap"><div class="covstrip">📅 <strong>Archive coverage:</strong> __DFROM__ – __DTO__ · Oct 2026: __NOCT__ days · Nov 2026: __NNOV__ days · Full dashboards since 27 Oct 2026</div><div class="covstrip" style="margin-top:8px">🗓️ <strong>Coverage by weekday:</strong> Mon __WDMON__ · Tue __WDTUE__ · Wed __WDWED__ · Thu __WDTHU__ · Fri __WDFRI__ · Sat __WDSAT__ · Sun 0 — the archive follows the Mon–Sat operating week, so there are no Sunday reports.</div><div class="covstrip" style="margin-top:8px">🧮 <strong>Archive completeness:</strong> __SPANDAYS__ calendar days in the span (__DFROM__ – __DTO__) · __NDAYS__ report days · __NMISS__ dates with no report (__MISSLIST__) — the archive follows the Mon–Sat operating week.</div><div class="covstrip" style="margin-top:8px">📊 <strong>Format share:</strong> Full dashboards __NDASH__ of __NDAYS__ days (__PDASH__%) · Text summaries __NSUM__ (__PSUM__%) — every day from 27 Oct 2026 onwards is a full dashboard in both languages.</div><div class="covstrip" style="margin-top:8px">🔗 <strong>Longest run:</strong> __RUNLEN__ consecutive report days (__RUNFROM__ – __RUNTO__) — the longest unbroken run in the archive, a full Mon–Sat operating week.</div><div class="covstrip" style="margin-top:8px">📆 <strong>Month share:</strong> Nov 2026 __NNOV__ of __NDAYS__ days (__PNOV__%) · Oct 2026 __NOCT__ days (__POCT__%) · Dec 2026 __NDEC__ days (__PDEC__%) — November is still the largest month, December the newest.</div><div class="covstrip" style="margin-top:8px">🔢 <strong>Reports by operating week:</strong> __WEEKLIST__ — each operating week runs Monday to Saturday.</div><div class="covstrip" style="margin-top:8px">🆕 <strong>Latest report:</strong> __LATESTDATE__ — __LATESTHEAD__</div><div class="covstrip" style="margin-top:8px">🚫 <strong>No-report dates explained:</strong> __NMISS__ dates have no report — __NSUNMISS__ are Sundays (no Sunday operation) and the only non-Sunday gap is __NONSUNLIST__.</div><div class="covstrip" style="margin-top:8px">📅 <strong>Saturday coverage:</strong> __NSATREP__ of __NSAT__ Saturdays in the span have a report (__PSAT__%) — Saturday is a full operating day, and the archive covers every one so far.</div><div class="covstrip" style="margin-top:8px">⚡ <strong>Latest 5 reports:</strong> __LATEST5__</div><div class="covstrip" style="margin-top:8px">🎄 <strong>December 2026 so far:</strong> __NDEC__ report days (1–__DECLAST__ Dec) · all __NDEC__ are full dashboards (__DECNDASH__ of __NDEC__) · every Mon–Sat operating day in the span has a report</div><div class="covstrip" style="margin-top:8px">🏁 <strong>Full-dashboard streak:</strong> __STREAK__ consecutive report days (__STREAKFROM__ – __DTO__) are full dashboards — the streak runs unbroken from the first full dashboard in the archive to the latest report.</div><div class="covstrip" style="margin-top:8px">🗓️ <strong>Current operating week:</strong> Mon __CURWKMON__ – Sat __CURWKSAT__ · __NCURWK__ report days so far (__CURWKLIST__) — the operating week containing the latest report.</div><div class="covstrip" style="margin-top:8px">📌 <strong>First &amp; latest:</strong> the archive opens on __FIRSTDATE__ — __FIRSTHEAD__ — and currently closes on __LATESTDATE__; __NDAYS__ report days separate the two ends.</div><div class="covstrip" style="margin-top:8px">🌐 <strong>Bilingual coverage:</strong> __NBILING__ of __NDAYS__ days (__PBILING__%) have full English + Traditional Chinese dashboard pairs — every dashboard day since 27 Oct 2026 is bilingual; the __NSUM__ earliest text-summary days (14–26 Oct 2026) are English only.</div><div class="covstrip" style="margin-top:8px">📐 <strong>Weekly rhythm:</strong> __WKRHYTHM__</div><div class="covstrip" style="margin-top:8px">✅ <strong>Operating-day coverage:</strong> __NOPREP__ of __NOPDAYS__ Mon–Sat operating days in the span have a report (__POPCOV__%) — Sundays are not operating days and are excluded; the single uncovered operating day is the archive’s one non-Sunday gap.</div><div class="covstrip" style="margin-top:8px">📈 <strong>Dashboards by month:</strong> __DASHBYMONTH__</div><div class="covstrip" style="margin-top:8px">🏠 <strong>Headline room mentions:</strong> __ROOMMENTIONS__ — __NROOMMENT__ room-day mentions in total; a day counts once for each room named in its headline, so the busiest headline rooms are not necessarily the busiest rooms overall.</div><div class=\"covstrip\" style=\"margin-top:8px\">🗓️ <strong>Latest month operating-day coverage:</strong> __LMNAME__ — __LMREP__ of __LMOPS__ Mon–Sat operating days so far have a report (__LMPCT__%)__LMMISS__</div><div class="covstrip" style="margin-top:8px">⏱️ <strong>Latest 7 calendar days:</strong> __L7FROM__ – __L7TO__ · __L7REP__ report days · __L7OPSREP__ of __L7OPS__ operating days covered (__L7PCT__%)__L7MISS__</div><div class="covstrip" style="margin-top:8px">📆 <strong>Latest 14 calendar days:</strong> __L14FROM__ – __L14TO__ · __L14REP__ report days · __L14OPSREP__ of __L14OPS__ operating days covered (__L14PCT__%)__L14MISS__</div><div class="covstrip" style="margin-top:8px">🗓️ <strong>Latest 30 calendar days:</strong> __L30FROM__ – __L30TO__ · __L30REP__ report days · __L30OPSREP__ of __L30OPS__ operating days covered (__L30PCT__%)__L30MISS__</div><div class="filterbar" id="drBar"><input id="drQ" type="search" placeholder="Search headlines, rooms, course codes…" aria-label="Search daily reports"><div class="frow"><span class="flab">Month:</span><button class="fbtn on" data-m="all" type="button">All</button><button class="fbtn" data-m="2026-12" type="button">Dec 2026 (__NDEC__)</button><button class="fbtn" data-m="2026-11" type="button">Nov 2026 (__NNOV__)</button><button class="fbtn" data-m="2026-10" type="button">Oct 2026 (__NOCT__)</button></div><div class="frow"><span class="flab">Type:</span><button class="fbtn on" data-t="all" type="button">All types</button><button class="fbtn" data-t="dashboard" type="button">Full dashboards (__NDASH__)</button><button class="fbtn" data-t="summary" type="button">Text summaries (__NSUM__)</button></div><div class="frow"><span class="flab">Range:</span><button class="fbtn on" data-r="all" type="button">All dates</button><button class="fbtn" data-r="7" type="button">Latest 7 days</button></div><div class="frow"><span class="flab">Room:</span><button class="fbtn on" data-room="all" type="button">All rooms</button><button class="fbtn" data-room="SM-11-01" type="button">SM-11-01</button><button class="fbtn" data-room="SM-11-02" type="button">SM-11-02</button><button class="fbtn" data-room="SM-11-03" type="button">SM-11-03</button><button class="fbtn" data-room="SM-11-04" type="button">SM-11-04</button><button class="fbtn" data-room="SM-11-05" type="button">SM-11-05</button><button class="fbtn" data-room="SM-11-06" type="button">SM-11-06</button><button class="fbtn" data-room="SM-11-07" type="button">SM-11-07</button><button class="fbtn" data-room="SM-11-08" type="button">SM-11-08</button></div><div class="drcount" id="drCount"></div></div><div class="list">
__ROWS__
</div>
<div id="drNone" class="drnone" style="display:none">No days match — try clearing the search or the filters.</div>
<p class="foot">Full dashboards (from 27 Oct 2026) are the visual day-end reports — KPI cards, longest-stop chart, 22:00 room status, evidence gallery and switch cross-check table. Earlier days are the text editions of the same consolidation. Each dashboard day is published in two editions — English and 繁體中文 — both in the same full dashboard format, switchable from the language pills on each page. Source data stays in the operations archive; this page is the published copy.</p>
</main>
<script>(function(){var rows=[].slice.call(document.querySelectorAll('.list .row'));var q=document.getElementById('drQ');var cnt=document.getElementById('drCount');var none=document.getElementById('drNone');var M='all',T='all',R='all',RM='all';function apply(){var s=(q.value||'').toLowerCase();var n=0;rows.forEach(function(r,idx){var ok=(!s||r.textContent.toLowerCase().indexOf(s)>-1)&&(M==='all'||r.getAttribute('data-month')===M)&&(T==='all'||r.getAttribute('data-type')===T)&&(R==='all'||idx<7)&&(RM==='all'||r.textContent.indexOf(RM)>-1);r.style.display=ok?'':'none';if(ok)n++;});cnt.textContent='Showing '+n+' of '+rows.length+' days';none.style.display=n?'none':'';}document.querySelectorAll('[data-m]').forEach(function(b){b.addEventListener('click',function(){M=b.getAttribute('data-m');document.querySelectorAll('[data-m]').forEach(function(x){x.classList.toggle('on',x===b)});apply();});});document.querySelectorAll('[data-t]').forEach(function(b){b.addEventListener('click',function(){T=b.getAttribute('data-t');document.querySelectorAll('[data-t]').forEach(function(x){x.classList.toggle('on',x===b)});apply();});});document.querySelectorAll('[data-r]').forEach(function(b){b.addEventListener('click',function(){R=b.getAttribute('data-r');document.querySelectorAll('[data-r]').forEach(function(x){x.classList.toggle('on',x===b)});apply();});});document.querySelectorAll('[data-room]').forEach(function(b){b.addEventListener('click',function(){RM=b.getAttribute('data-room');document.querySelectorAll('[data-room]').forEach(function(x){x.classList.toggle('on',x===b)});apply();});});q.addEventListener('input',apply);apply();})();</script>
</body>
</html>
"""
    from collections import Counter as _C
    _mc = _C(e['date'][:7] for e in entries)
    import datetime as _dt
    _wd = _C(_dt.date.fromisoformat(e['date']).weekday() for e in entries)
    _wdsub = [('__WDMON__', str(_wd.get(0, 0))), ('__WDTUE__', str(_wd.get(1, 0))), ('__WDWED__', str(_wd.get(2, 0))), ('__WDTHU__', str(_wd.get(3, 0))), ('__WDFRI__', str(_wd.get(4, 0))), ('__WDSAT__', str(_wd.get(5, 0)))]
    _ds = sorted(e['date'] for e in entries)
    _d0 = _dt.date.fromisoformat(_ds[0]); _d1 = _dt.date.fromisoformat(_ds[-1]); _all = [str(_d0 + _dt.timedelta(days=_i)) for _i in range((_d1 - _d0).days + 1)]; _miss = [_x for _x in _all if _x not in set(_ds)]; _missl = ', '.join('%d %s %s (%s)' % (_dt.date.fromisoformat(_x).day, ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][_dt.date.fromisoformat(_x).month - 1], _dt.date.fromisoformat(_x).year, ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][_dt.date.fromisoformat(_x).weekday()]) for _x in _miss); _misslz = ', '.join('%d 年 %d 月 %d 日（%s）' % (_dt.date.fromisoformat(_x).year, _dt.date.fromisoformat(_x).month, _dt.date.fromisoformat(_x).day, ['週一','週二','週三','週四','週五','週六','週日'][_dt.date.fromisoformat(_x).weekday()]) for _x in _miss); _sunmiss = [x for x in _miss if _dt.date.fromisoformat(x).weekday() == 6]; _nonsun = [x for x in _miss if _dt.date.fromisoformat(x).weekday() != 6]; _nonsunl = ', '.join('%d %s %s (%s)' % (_dt.date.fromisoformat(x).day, ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][_dt.date.fromisoformat(x).month - 1], _dt.date.fromisoformat(x).year, ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][_dt.date.fromisoformat(x).weekday()]) for x in _nonsun); _nonsunlz = ', '.join('%d 年 %d 月 %d 日（%s）' % (_dt.date.fromisoformat(x).year, _dt.date.fromisoformat(x).month, _dt.date.fromisoformat(x).day, ['週一','週二','週三','週四','週五','週六','週日'][_dt.date.fromisoformat(x).weekday()]) for x in _nonsun); _extra = [('__SPANDAYS__', str(len(_all))), ('__NMISS__', str(len(_miss))), ('__MISSLIST__', _missl), ('__MISSLISTZH__', _misslz), ('__NSUNMISS__', str(len(_sunmiss))), ('__NONSUNLIST__', _nonsunl), ('__NONSUNLISTZH__', _nonsunlz)]
    _bd = [_dt.date.fromisoformat(_x) for _x in _ds]; _bl = _bc = 1; _be = _bd[0]
    for _a, _b in zip(_bd, _bd[1:]):
        _bc = _bc + 1 if (_b - _a).days == 1 else 1
        if _bc >= _bl: _bl, _be = _bc, _b
    _bs = _be - _dt.timedelta(days=_bl - 1); _fmt = lambda _d: '%d %s %s' % (_d.day, ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][_d.month - 1], _d.year); _fmtz = lambda _d: '%d 年 %d 月 %d 日' % (_d.year, _d.month, _d.day)
    _extra += [('__RUNLEN__', str(_bl)), ('__RUNFROM__', _fmt(_bs)), ('__RUNTO__', _fmt(_be)), ('__RUNFROMZH__', _fmtz(_bs)), ('__RUNTOZH__', _fmtz(_be))]
    _satall = [_x for _x in _all if _dt.date.fromisoformat(_x).weekday() == 5]; _satrep = [x for x in _ds if _dt.date.fromisoformat(x).weekday() == 5]; _extra += [('__NSAT__', str(len(_satall))), ('__NSATREP__', str(len(_satrep))), ('__PSAT__', '%.1f' % (100.0 * len(_satrep) / max(1, len(_satall))))]
    _extra += [('__PNOV__', '%.1f' % (100.0 * _mc.get('2026-11', 0) / len(entries))), ('__POCT__', '%.1f' % (100.0 * _mc.get('2026-10', 0) / len(entries)))]
    _wk = {}
    for _x in _ds:
        _d = _dt.date.fromisoformat(_x); _mon = _d - _dt.timedelta(days=_d.weekday()); _wk[_mon] = _wk.get(_mon, 0) + 1
    _wkl = ' · '.join('Week of %s: %d' % (_fmt(_m), _wk[_m]) for _m in sorted(_wk))
    _wkz = ' · '.join('%s 起嗰週：%d 日' % (_fmtz(_m), _wk[_m]) for _m in sorted(_wk))
    _extra += [('__WEEKLIST__', _wkl), ('__WEEKLISTZH__', _wkz)]
    _fst = min(entries, key=lambda e: e['date']); _fstd = _dt.date.fromisoformat(_fst['date']); _extra += [('__FIRSTDATE__', _fmt(_fstd)), ('__FIRSTDATEZH__', _fmtz(_fstd)), ('__FIRSTHEAD__', html.escape(_fst['headline']))]
    _lat = max(entries, key=lambda e: e['date']); _latd = _dt.date.fromisoformat(_lat['date']); _extra += [('__LATESTDATE__', _fmt(_latd)), ('__LATESTDATEZH__', _fmtz(_latd)), ('__LATESTHEAD__', html.escape(_lat['headline']))]
    _top5 = sorted(entries, key=lambda e: e['date'], reverse=True)[:5]; _l5 = ' · '.join('<a href="daily-%s.html">%s</a>' % (_e['date'], _fmt(_dt.date.fromisoformat(_e['date']))) for _e in _top5); _l5z = ' · '.join('<a href="daily-%s-zh.html">%s</a>' % (_e['date'], _fmtz(_dt.date.fromisoformat(_e['date']))) for _e in _top5); _extra += [('__LATEST5__', _l5), ('__LATEST5ZH__', _l5z)]
    _se = sorted(entries, key=lambda e: e['date']); _sk = 0
    for _e in reversed(_se):
        if _e['type'] == 'dashboard': _sk += 1
        else: break
    _extra += [('__STREAK__', str(_sk)), ('__STREAKFROM__', _fmt(_dt.date.fromisoformat(_se[len(_se) - _sk]['date'])) if _sk else ''), ('__STREAKFROMZH__', _fmtz(_dt.date.fromisoformat(_se[len(_se) - _sk]['date'])) if _sk else '')]
    _ltd=_dt.date.fromisoformat(_ds[-1]); _cwmon=_ltd-_dt.timedelta(days=_ltd.weekday()); _cwsat=_cwmon+_dt.timedelta(days=5); _cwd=[_x for _x in _ds if _cwmon <= _dt.date.fromisoformat(_x) <= _ltd]; _extra += [('__CURWKMON__', _fmt(_cwmon)), ('__CURWKSAT__', _fmt(_cwsat)), ('__CURWKMONZH__', _fmtz(_cwmon)), ('__CURWKSATZH__', _fmtz(_cwsat)), ('__NCURWK__', str(len(_cwd))), ('__CURWKLIST__', ' · '.join(_fmt(_dt.date.fromisoformat(_x)) for _x in _cwd)), ('__CURWKLISTZH__', ' · '.join(_fmtz(_dt.date.fromisoformat(_x)) for _x in _cwd))]
    _dm={}; _tm={}
    for e in entries:
        _m=e['date'][:7]; _tm[_m]=_tm.get(_m,0)+1
        if e['type']=='dashboard': _dm[_m]=_dm.get(_m,0)+1
    _MONL=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    _dbm=' \u00b7 '.join('%s %s %d of %d days (%.1f%%)' % (_MONL[int(_m[5:7])-1], _m[:4], _dm.get(_m,0), _tm[_m], 100.0*_dm.get(_m,0)/_tm[_m]) for _m in sorted(_tm)) + ' \u2014 the text-summary format belongs to October 2026 only; November and December are all full dashboards.'
    _dbmz=' \u00b7 '.join('%s \u5e74 %d \u6708 %d / %d \u65e5\uff08%.1f%%\uff09' % (_m[:4], int(_m[5:7]), _dm.get(_m,0), _tm[_m], 100.0*_dm.get(_m,0)/_tm[_m]) for _m in sorted(_tm)) + ' \u2014 \u6587\u5b57\u7e3d\u7d50\u683c\u5f0f\u53ea\u5c6c\u65bc 2026 \u5e74 10 \u6708\uff1b11 \u6708\u540c 12 \u6708\u5168\u90e8\u4fc2\u5b8c\u6574\u5100\u8868\u677f\u3002'
    _extra += [('__DASHBYMONTH__', _dbm), ('__DASHBYMONTHZH__', _dbmz)]
    import datetime as _dt
    _wk={}
    for e in entries:
        _d=_dt.date.fromisoformat(e['date']); _m=_d-_dt.timedelta(days=_d.weekday()); _wk[_m]=_wk.get(_m,0)+1
    _nw=len(_wk); _full=sum(1 for v in _wk.values() if v==6); _avg=len(entries)/_nw
    _wr='%d report days across %d operating weeks (Mon\u2013Sat) \u2014 an average of %.1f report days a week; %d of the %d weeks are full six-day weeks, and the only short weeks are the first two (the archive opens mid-week on 14 Oct 2026, and Mon 19 Oct 2026 is the archive\u2019s single non-Sunday gap).' % (len(entries), _nw, _avg, _full, _nw)
    _wrz='%d \u65e5\u5831\u544a\u5206\u4f48 %d \u500b\u71df\u904b\u9031\uff08\u9031\u4e00\u81f3\u9031\u516d\uff09\uff0c\u5e73\u5747\u6bcf\u9031 %.1f \u65e5\uff1b%d \u500b\u9031\u4fc2\u5b8c\u6574\u516d\u65e5\u9031\uff0c\u552f\u4e00\u5169\u500b\u672a\u6eff\u9031\u4fc2\u6700\u521d\u5169\u9031\uff08\u5b58\u6a94\u7531 2026 \u5e74 10 \u6708 14 \u65e5\u9031\u4e2d\u958b\u59cb\uff0c\u800c 10 \u6708 19 \u65e5\u9031\u4e00\u4fc2\u5b58\u6a94\u552f\u4e00\u975e\u9031\u65e5\u7f3a\u53e3\uff09\u3002' % (len(entries), _nw, _avg, _full)
    _extra += [('__WKRHYTHM__', _wr), ('__WKRHYTHMZH__', _wrz)]
    _bil=sum(1 for e in entries if e.get('zh')); _opd=[_x for _x in _all if _dt.date.fromisoformat(_x).weekday()!=6]; _opr=[_x for _x in _ds if _dt.date.fromisoformat(_x).weekday()!=6]; _extra += [('__NOPDAYS__', str(len(_opd))), ('__NOPREP__', str(len(_opr))), ('__POPCOV__', '%.1f' % (100.0*len(_opr)/max(1,len(_opd))))]; _extra += [('__NBILING__', str(_bil)), ('__PBILING__', '%.1f' % (100.0 * _bil / max(1, len(entries))))]
    _dec=[e for e in entries if e['date'].startswith('2026-12')]; _extra += [('__NDEC__', str(len(_dec))), ('__DECLAST__', str(max(int(e['date'][8:10]) for e in _dec)) if _dec else ''), ('__PDEC__', '%.1f' % (100.0 * len(_dec) / max(1, len(entries)))), ('__DECNDASH__', str(sum(1 for e in _dec if e['type']=='dashboard')))]
    import re as _re2; _rm=_C(); 
    for _e in entries:
        for _r in set(_re2.findall(r'SM-11-0[1-8]', _e.get('headline',''))): _rm[_r]+=1
    _rml=' · '.join('%s %d' % (_r,_c) for _r,_c in sorted(_rm.items(), key=lambda kv:(-kv[1],kv[0]))); _extra += [('__ROOMMENTIONS__', _rml), ('__ROOMMENTIONSZH__', _rml), ('__NROOMMENT__', str(sum(_rm.values())))]
    _lmy=int(_ds[-1][:4]); _lmm=int(_ds[-1][5:7]); _lmstart=_dt.date(_lmy,_lmm,1); _lmops=[str(_lmstart+_dt.timedelta(days=_i)) for _i in range((_d1-_lmstart).days+1) if (_lmstart+_dt.timedelta(days=_i)).weekday()!=6]; _lmrep=[_x for _x in _ds if _x[:7]==_ds[-1][:7]]; _lmmissd=[_x for _x in _lmops if _x not in set(_ds)]; _lmname='%s %d' % (_MONL[_lmm-1], _lmy); _lmnamez='%d 年 %d 月' % (_lmy,_lmm); _lmmisst=(' — every operating day in the month so far is covered.' if not _lmmissd else ' — missing: '+', '.join(_fmt(_dt.date.fromisoformat(_x)) for _x in _lmmissd)); _lmmisstz=(' — 本月至今每個運作日都有報告。' if not _lmmissd else ' — 未覆蓋：'+'、'.join(_fmtz(_dt.date.fromisoformat(_x)) for _x in _lmmissd)); _extra += [('__LMNAME__', _lmname), ('__LMNAMEZH__', _lmnamez), ('__LMREP__', str(len(_lmrep))), ('__LMOPS__', str(len(_lmops))), ('__LMPCT__', '%.1f' % (100.0*len(_lmrep)/max(1,len(_lmops)))), ('__LMMISS__', _lmmisst), ('__LMMISSZH__', _lmmisstz)]
    _l7from=_d1-_dt.timedelta(days=6); _l7days=[_d1-_dt.timedelta(days=_i) for _i in range(6,-1,-1)]; _l7rep=[_x for _x in _ds if _dt.date.fromisoformat(_x)>=_l7from]; _l7ops=[_x for _x in _l7days if _x.weekday()!=6]; _l7opsrep=[_x for _x in _l7ops if str(_x) in set(_ds)]; _l7missd=[_x for _x in _l7ops if str(_x) not in set(_ds)]; _l7misst=(' \u2014 every operating day in the window has a report.' if not _l7missd else ' \u2014 missing: '+', '.join(_fmt(_x) for _x in _l7missd)); _l7misstz=(' \u2014 \u671f\u9593\u5167\u6bcf\u500b\u904b\u4f5c\u65e5\u90fd\u6709\u5831\u544a\u3002' if not _l7missd else ' \u2014 \u672a\u8986\u84cb\uff1a'+'\u3001'.join(_fmtz(_x) for _x in _l7missd)); _extra += [('__L7FROM__', _fmt(_l7from)), ('__L7TO__', _fmt(_d1)), ('__L7FROMZH__', _fmtz(_l7from)), ('__L7TOZH__', _fmtz(_d1)), ('__L7REP__', str(len(_l7rep))), ('__L7OPS__', str(len(_l7ops))), ('__L7OPSREP__', str(len(_l7opsrep))), ('__L7PCT__', '%.1f' % (100.0*len(_l7opsrep)/max(1,len(_l7ops)))), ('__L7MISS__', _l7misst), ('__L7MISSZH__', _l7misstz)]
    _l14from=_d1-_dt.timedelta(days=13); _l14days=[_d1-_dt.timedelta(days=_i) for _i in range(13,-1,-1)]; _l14rep=[_x for _x in _ds if _dt.date.fromisoformat(_x)>=_l14from]; _l14ops=[_x for _x in _l14days if _x.weekday()!=6]; _l14opsrep=[_x for _x in _l14ops if str(_x) in set(_ds)]; _l14missd=[_x for _x in _l14ops if str(_x) not in set(_ds)]; _l14misst=(' \u2014 every operating day in the window has a report.' if not _l14missd else ' \u2014 missing: '+', '.join(_fmt(_x) for _x in _l14missd)); _l14misstz=(' \u2014 \u671f\u9593\u5167\u6bcf\u500b\u904b\u4f5c\u65e5\u90fd\u6709\u5831\u544a\u3002' if not _l14missd else ' \u2014 \u672a\u8986\u84cb\uff1a'+'\u3001'.join(_fmtz(_x) for _x in _l14missd)); _extra += [('__L14FROM__', _fmt(_l14from)), ('__L14TO__', _fmt(_d1)), ('__L14FROMZH__', _fmtz(_l14from)), ('__L14TOZH__', _fmtz(_d1)), ('__L14REP__', str(len(_l14rep))), ('__L14OPS__', str(len(_l14ops))), ('__L14OPSREP__', str(len(_l14opsrep))), ('__L14PCT__', '%.1f' % (100.0*len(_l14opsrep)/max(1,len(_l14ops)))), ('__L14MISS__', _l14misst), ('__L14MISSZH__', _l14misstz)]
    _l30from=_d1-_dt.timedelta(days=29); _l30days=[_d1-_dt.timedelta(days=_i) for _i in range(29,-1,-1)]; _l30rep=[_x for _x in _ds if _dt.date.fromisoformat(_x)>=_l30from]; _l30ops=[_x for _x in _l30days if _x.weekday()!=6]; _l30opsrep=[_x for _x in _l30ops if str(_x) in set(_ds)]; _l30missd=[_x for _x in _l30ops if str(_x) not in set(_ds)]; _l30misst=(' \u2014 every operating day in the window has a report.' if not _l30missd else ' \u2014 missing: '+', '.join(_fmt(_x) for _x in _l30missd)); _l30misstz=(' \u2014 \u671f\u9593\u5167\u6bcf\u500b\u904b\u4f5c\u65e5\u90fd\u6709\u5831\u544a\u3002' if not _l30missd else ' \u2014 \u672a\u8986\u84cb\uff1a'+'\u3001'.join(_fmtz(_x) for _x in _l30missd)); _extra += [('__L30FROM__', _fmt(_l30from)), ('__L30TO__', _fmt(_d1)), ('__L30FROMZH__', _fmtz(_l30from)), ('__L30TOZH__', _fmtz(_d1)), ('__L30REP__', str(len(_l30rep))), ('__L30OPS__', str(len(_l30ops))), ('__L30OPSREP__', str(len(_l30opsrep))), ('__L30PCT__', '%.1f' % (100.0*len(_l30opsrep)/max(1,len(_l30ops)))), ('__L30MISS__', _l30misst), ('__L30MISSZH__', _l30misstz)]
    index = tpl
    for _k, _v in _wdsub: index = index.replace(_k, _v)
    for _k, _v in _extra: index = index.replace(_k, _v)
    index = index.replace('__DFROM__', _ds[0]).replace('__DTO__', _ds[-1]).replace('__NOCT__', str(_mc.get('2026-10', 0))).replace('__NNOV__', str(_mc.get('2026-11', 0))).replace('__PDASH__', '%.1f' % (100.0 * ndash / len(entries))).replace('__PSUM__', '%.1f' % (100.0 * (len(entries) - ndash) / len(entries))).replace('__NDAYS__', str(len(entries))).replace('__NDASH__', str(ndash)).replace('__NSUM__', str(len(entries) - ndash)).replace('__ROWS__', '\n'.join(rows))
    ipath = os.path.join(SITE, 'shekmun-daily-reports.html')
    open(ipath, 'w', encoding='utf-8').write(index)
    z = tpl
    z = z.replace('<html lang="en">', '<html lang="zh-Hant">')
    z = z.replace('<title>Daily Summary Reports · ShekMun Campus · Support Portal</title>', '<title>每日總結報告 · 石門校園 · Support Portal</title>')
    z = z.replace('<h1>📋 ShekMun Campus — Daily Summary Reports</h1>', '<h1>📋 石門校園 — 每日總結報告</h1>')
    zh_sub = '<div class="sub">每個運作日的石門校園日終 AVoIP 總結，永久存檔於此。每份報告整合當日八輪日誌擷取（08:00–22:00）：合併事件時間線、各問題狀態，以及唯讀的 16 部交換機交叉檢查。新報告於每晚 22:00 整合運行後自動加入。<a href="remote-campus-zh.html">← 遙距校園</a> · <a href="shekmun-campus-zh.html">SOP</a> · <a href="shekmun-case-handling-zh.html">已知問題處理</a></div>'
    z = re.sub(r'<div class="sub">.*?</div>', lambda m: zh_sub, z, count=1, flags=re.S)
    z = z.replace('<span class="ver">__NDAYS__ days archived</span><span>__NDASH__ full dashboards</span><span>Operating days: Mon–Sat</span><span>All times HKT</span>', '<span class="ver">已存檔 __NDAYS__ 日</span><span>__NDASH__ 份完整儀表板</span><span>運作日：週一至週六</span><span>所有時間為香港時間</span>')
    z = z.replace('<a class="on" href="shekmun-daily-reports.html">English</a><a href="shekmun-daily-reports-zh.html">繁體中文</a>', '<a href="shekmun-daily-reports.html">English</a><a class="on" href="shekmun-daily-reports-zh.html">繁體中文</a>')
    zh_foot = '<p class="foot">完整儀表板（2026 年 10 月 27 日起）是視覺化的日終報告 — KPI 卡、最長停源圖、22:00 房間狀態、證據相簿及交換機交叉檢查表。較早日子是同一整合的文字版。每個儀表板日子均有 English 及繁體中文兩個版本，格式相同，可用每頁的語言按鈕切換。原始數據留在運作存檔；本頁是發佈副本。</p>'
    z = re.sub(r'<p class="foot">.*?</p>', lambda m: zh_foot, z, count=1, flags=re.S)
    z = z.replace('placeholder="Search headlines, rooms, course codes\u2026" aria-label="Search daily reports"', 'placeholder="搜尋標題、房間、課程編號\u2026" aria-label="搜尋每日報告"')
    z = z.replace('<span class="flab">Month:</span>', '<span class="flab">月份：</span>')
    z = z.replace('<span class="flab">Type:</span>', '<span class="flab">類型：</span>')
    z = z.replace('data-m="all" type="button">All<', 'data-m="all" type="button">全部<')
    z = z.replace('>Nov 2026 (__NNOV__)<', '>2026 年 11 月 (__NNOV__)<')
    z = z.replace('>Dec 2026 (__NDEC__)<', '>2026 年 12 月 (__NDEC__)<')
    z = z.replace('>Oct 2026 (__NOCT__)<', '>2026 年 10 月 (__NOCT__)<')
    z = z.replace('📅 <strong>Archive coverage:</strong> __DFROM__ – __DTO__ · Oct 2026: __NOCT__ days · Nov 2026: __NNOV__ days · Full dashboards since 27 Oct 2026', '📅 <strong>存檔覆蓋：</strong> __DFROM__ – __DTO__ · 2026 年 10 月：__NOCT__ 日 · 2026 年 11 月：__NNOV__ 日 · 完整儀表板由 2026 年 10 月 27 日起')
    z = z.replace('>All types<', '>全部類型<')
    z = z.replace('>Full dashboards (__NDASH__)<', '>完整儀表板 (__NDASH__)<')
    z = z.replace('>Text summaries (__NSUM__)<', '>文字總結 (__NSUM__)<')
    z = z.replace('>No days match \u2014 try clearing the search or the filters.<', '>冇符合條件嘅日子 — 試下清除搜尋或篩選。<')
    z = z.replace('<span class="flab">Range:</span>', '<span class="flab">範圍：</span>')
    z = z.replace('<span class="flab">Room:</span>', '<span class="flab">房間：</span>')
    z = z.replace('>All rooms<', '>全部房間<')
    z = z.replace('>All dates<', '>全部日子<')
    z = z.replace('>Latest 7 days<', '>最近 7 日<')
    z = z.replace('🗓️ <strong>Coverage by weekday:</strong> Mon __WDMON__ · Tue __WDTUE__ · Wed __WDWED__ · Thu __WDTHU__ · Fri __WDFRI__ · Sat __WDSAT__ · Sun 0 — the archive follows the Mon–Sat operating week, so there are no Sunday reports.', '🗓️ <strong>按星期覆蓋：</strong>週一 __WDMON__ · 週二 __WDTUE__ · 週三 __WDWED__ · 週四 __WDTHU__ · 週五 __WDFRI__ · 週六 __WDSAT__ · 週日 0 — 存檔跟隨週一至週六嘅運作週，所以冇星期日報告。')
    z = z.replace('🧮 <strong>Archive completeness:</strong> __SPANDAYS__ calendar days in the span (__DFROM__ – __DTO__) · __NDAYS__ report days · __NMISS__ dates with no report (__MISSLIST__) — the archive follows the Mon–Sat operating week.', '🧮 <strong>存檔完整度：</strong>跨度共 __SPANDAYS__ 個曆日（__DFROM__ – __DTO__）· 有報告 __NDAYS__ 日 · __NMISS__ 日冇報告（__MISSLISTZH__）— 存檔跟隨週一至週六嘅運作週。')
    z = z.replace('🚫 <strong>No-report dates explained:</strong> __NMISS__ dates have no report — __NSUNMISS__ are Sundays (no Sunday operation) and the only non-Sunday gap is __NONSUNLIST__.', '🚫 <strong>冇報告日子說明：</strong>共 __NMISS__ 日冇報告 — 其中 __NSUNMISS__ 日係週日（週日唔運作），唯一非週日缺口係 __NONSUNLISTZH__。')
    z = z.replace('📊 <strong>Format share:</strong> Full dashboards __NDASH__ of __NDAYS__ days (__PDASH__%) · Text summaries __NSUM__ (__PSUM__%) — every day from 27 Oct 2026 onwards is a full dashboard in both languages.', '📊 <strong>格式佔比：</strong>完整儀表板 __NDASH__ / __NDAYS__ 日（__PDASH__%）· 文字總結 __NSUM__（__PSUM__%）— 2026 年 10 月 27 日起每一日均為雙語完整儀表板。')
    z = z.replace('🔗 <strong>Longest run:</strong> __RUNLEN__ consecutive report days (__RUNFROM__ – __RUNTO__) — the longest unbroken run in the archive, a full Mon–Sat operating week.', '🔗 <strong>最長連續：</strong>連續 __RUNLEN__ 日有報告（__RUNFROMZH__ – __RUNTOZH__）— 存檔入面最長嘅不間斷連續段，即完整嘅週一至週六運作週。')
    z = z.replace('📆 <strong>Month share:</strong> Nov 2026 __NNOV__ of __NDAYS__ days (__PNOV__%) · Oct 2026 __NOCT__ days (__POCT__%) · Dec 2026 __NDEC__ days (__PDEC__%) — November is still the largest month, December the newest.', '📆 <strong>月份佔比：</strong>2026 年 11 月 __NNOV__ / __NDAYS__ 日（__PNOV__%）· 2026 年 10 月 __NOCT__ 日（__POCT__%）· 2026 年 12 月 __NDEC__ 日（__PDEC__%）— 11 月仍然係最大月份，12 月係最新月份。')
    z = z.replace('🔢 <strong>Reports by operating week:</strong> __WEEKLIST__ — each operating week runs Monday to Saturday.', '🔢 <strong>按運作週報告量：</strong>__WEEKLISTZH__ — 每個運作週由週一至週六。')
    z = z.replace('🆕 <strong>Latest report:</strong> __LATESTDATE__ — __LATESTHEAD__', '🆕 <strong>最新報告：</strong>__LATESTDATEZH__ — __LATESTHEAD__')
    z = z.replace('⚡ <strong>Latest 5 reports:</strong> __LATEST5__', '⚡ <strong>最新 5 份報告：</strong>__LATEST5ZH__')
    z = z.replace('🏁 <strong>Full-dashboard streak:</strong> __STREAK__ consecutive report days (__STREAKFROM__ – __DTO__) are full dashboards — the streak runs unbroken from the first full dashboard in the archive to the latest report.', '🏁 <strong>完整儀表板連續紀錄：</strong>連續 __STREAK__ 日報告（__STREAKFROMZH__ – __DTO__）均為完整儀表板 — 由存檔第一份完整儀表板起一路連續至最新報告。')
    z = z.replace('📌 <strong>First &amp; latest:</strong> the archive opens on __FIRSTDATE__ — __FIRSTHEAD__ — and currently closes on __LATESTDATE__; __NDAYS__ report days separate the two ends.', '📌 <strong>首尾對照：</strong>存檔由 __FIRSTDATEZH__ 開始 — __FIRSTHEAD__ — 而家去到 __LATESTDATEZH__；首尾之間共有報告 __NDAYS__ 日。')
    z = z.replace('🌐 <strong>Bilingual coverage:</strong> __NBILING__ of __NDAYS__ days (__PBILING__%) have full English + Traditional Chinese dashboard pairs — every dashboard day since 27 Oct 2026 is bilingual; the __NSUM__ earliest text-summary days (14–26 Oct 2026) are English only.', '🌐 <strong>雙語覆蓋：</strong>__NDAYS__ 日入面有 __NBILING__ 日（__PBILING__%）係英文＋繁體中文完整儀表板配對 — 2026 年 10 月 27 日起每個儀表板日都係雙語；最早嘅 __NSUM__ 日文字總結（2026 年 10 月 14–26 日）只有英文版。')
    z = z.replace('📐 <strong>Weekly rhythm:</strong> __WKRHYTHM__', '📐 <strong>每週節奏：</strong>__WKRHYTHMZH__')
    z = z.replace('📈 <strong>Dashboards by month:</strong> __DASHBYMONTH__', '📈 <strong>按月完整儀表板：</strong>__DASHBYMONTHZH__')
    z = z.replace('✅ <strong>Operating-day coverage:</strong> __NOPREP__ of __NOPDAYS__ Mon–Sat operating days in the span have a report (__POPCOV__%) — Sundays are not operating days and are excluded; the single uncovered operating day is the archive’s one non-Sunday gap.', '✅ <strong>運作日覆蓋：</strong>跨度內 __NOPDAYS__ 個週一至週六運作日有報告 __NOPREP__ 日（__POPCOV__%）— 週日唔係運作日，唔計入；唯一未覆蓋嘅運作日係存檔嗰個非週日缺口。')
    z = z.replace('🏠 <strong>Headline room mentions:</strong> __ROOMMENTIONS__ — __NROOMMENT__ room-day mentions in total; a day counts once for each room named in its headline, so the busiest headline rooms are not necessarily the busiest rooms overall.', '🏠 <strong>標題房間提及：</strong>__ROOMMENTIONSZH__ — 合共 __NROOMMENT__ 個房間日提及；一日標題入面每提及一間房計一次，所以標題最常出現嘅房間唔一定係整體最忙嘅房間。')
    z = z.replace('🗓️ <strong>Latest month operating-day coverage:</strong> __LMNAME__ — __LMREP__ of __LMOPS__ Mon–Sat operating days so far have a report (__LMPCT__%)__LMMISS__', '🗓️ <strong>最新月份運作日覆蓋：</strong>__LMNAMEZH__ — 至今 __LMOPS__ 個週一至週六運作日有報告 __LMREP__ 日（__LMPCT__%）__LMMISSZH__')
    z = z.replace('⏱️ <strong>Latest 7 calendar days:</strong> __L7FROM__ – __L7TO__ · __L7REP__ report days · __L7OPSREP__ of __L7OPS__ operating days covered (__L7PCT__%)__L7MISS__', '⏱️ <strong>最近 7 個曆日：</strong>__L7FROMZH__ – __L7TOZH__ · 有報告 __L7REP__ 日 · 運作日覆蓋 __L7OPSREP__/__L7OPS__（__L7PCT__%）__L7MISSZH__')
    z = z.replace('📆 <strong>Latest 14 calendar days:</strong> __L14FROM__ – __L14TO__ · __L14REP__ report days · __L14OPSREP__ of __L14OPS__ operating days covered (__L14PCT__%)__L14MISS__', '📆 <strong>最近 14 個曆日：</strong>__L14FROMZH__ – __L14TOZH__ · 有報告 __L14REP__ 日 · 運作日覆蓋 __L14OPSREP__/__L14OPS__（__L14PCT__%）__L14MISSZH__')
    z = z.replace('🗓️ <strong>Latest 30 calendar days:</strong> __L30FROM__ – __L30TO__ · __L30REP__ report days · __L30OPSREP__ of __L30OPS__ operating days covered (__L30PCT__%)__L30MISS__', '🗓️ <strong>最近 30 個曆日：</strong>__L30FROMZH__ – __L30TOZH__ · 有報告 __L30REP__ 日 · 運作日覆蓋 __L30OPSREP__/__L30OPS__（__L30PCT__%）__L30MISSZH__')
    z = z.replace('🗓️ <strong>Current operating week:</strong> Mon __CURWKMON__ – Sat __CURWKSAT__ · __NCURWK__ report days so far (__CURWKLIST__) — the operating week containing the latest report.', '🗓️ <strong>本週運作週：</strong>週一 __CURWKMONZH__ – 週六 __CURWKSATZH__ · 至今有報告 __NCURWK__ 日（__CURWKLISTZH__）— 即最新報告所在嘅運作週。')
    z = z.replace('🎄 <strong>December 2026 so far:</strong> __NDEC__ report days (1–__DECLAST__ Dec) · all __NDEC__ are full dashboards (__DECNDASH__ of __NDEC__) · every Mon–Sat operating day in the span has a report', '🎄 <strong>2026 年 12 月至今：</strong>有報告 __NDEC__ 日（12 月 1–__DECLAST__ 日）· 全部 __NDEC__ 日均為完整儀表板（__DECNDASH__ / __NDEC__）· 跨度內每個週一至週六運作日都有報告')
    z = z.replace('📅 <strong>Saturday coverage:</strong> __NSATREP__ of __NSAT__ Saturdays in the span have a report (__PSAT__%) — Saturday is a full operating day, and the archive covers every one so far.', '📅 <strong>週六覆蓋：</strong>跨度內 __NSAT__ 個週六有報告 __NSATREP__ 日（__PSAT__%）— 週六係完整運作日，存檔至今覆蓋每一個週六。')
    z = z.replace("cnt.textContent='Showing '+n+' of '+rows.length+' days'", "cnt.textContent='顯示 '+n+' / '+rows.length+' 日'")
    zhindex = z
    for _k, _v in _wdsub: zhindex = zhindex.replace(_k, _v)
    for _k, _v in _extra: zhindex = zhindex.replace(_k, _v)
    zhindex = zhindex.replace('__DFROM__', _ds[0]).replace('__DTO__', _ds[-1]).replace('__NOCT__', str(_mc.get('2026-10', 0))).replace('__NNOV__', str(_mc.get('2026-11', 0))).replace('__PDASH__', '%.1f' % (100.0 * ndash / len(entries))).replace('__PSUM__', '%.1f' % (100.0 * (len(entries) - ndash) / len(entries))).replace('__NDAYS__', str(len(entries))).replace('__NDASH__', str(ndash)).replace('__NSUM__', str(len(entries) - ndash)).replace('__ROWS__', '\n'.join(rows_zh))
    open(os.path.join(SITE, 'shekmun-daily-reports-zh.html'), 'w', encoding='utf-8').write(zhindex)
    _spnav_into_file(ipath, 'en', 'remote', 'shekmun-daily-reports-zh.html')
    _spnav_into_file(os.path.join(SITE, 'shekmun-daily-reports-zh.html'), 'zh', 'remote', 'shekmun-daily-reports.html')
    print('built index (EN+ZH) +', len(built), 'day pages')

if __name__ == '__main__':
    main()
