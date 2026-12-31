#!/usr/bin/env python3
"""Build mobile-friendly H5 pages from Markdown 策划案.

Usage:
    python3 tools/build_h5.py docs/design/worldview-v4.md [more.md ...]

Rules (team convention):
- Markdown (.md) under docs/design/ is the source of truth.
- H5 output goes to docs/h5/<name>.html (self-contained: inline CSS/JS, no CDN).
- Run this script after every change to a 策划案 so md and H5 stay in sync.
"""
from __future__ import annotations

import datetime as _dt
import html as _html
import re
import sys
from pathlib import Path
from string import Template

import markdown

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "docs" / "h5"
GITHUB_BLOB = "https://github.com/yangshengjie2027/dream_game/blob/main/"


def extract_first_h1(md_text: str) -> tuple[str, str]:
    """Return (h1_text, md_without_first_h1)."""
    m = re.search(r"^#\s+(.+?)\s*$", md_text, flags=re.M)
    if not m:
        return "", md_text
    h1 = m.group(1).strip()
    rest = (md_text[: m.start()] + md_text[m.end() :]).lstrip("\n")
    return h1, rest


def build_toc(md_html: str) -> tuple[str, list[tuple[int, str, str]]]:
    toc: list[tuple[int, str, str]] = []
    counters = [0, 0]

    def repl(m: re.Match) -> str:
        level = int(m.group(1))
        attrs = m.group(2) or ""
        inner = m.group(3)
        attrs = re.sub(r'\s+id="[^"]*"', "", attrs)
        if level == 2:
            counters[0] += 1
            counters[1] = 0
            hid = "sec-%d" % counters[0]
        else:
            counters[1] += 1
            hid = "sec-%d-%d" % (counters[0], counters[1])
        plain = re.sub(r"<[^>]+>", "", inner).strip()
        toc.append((level, hid, plain))
        return '<h%d id="%s"%s>%s</h%d>' % (level, hid, attrs, inner, level)

    md_html = re.sub(r"<h([23])([^>]*)>(.*?)</h\1>", repl, md_html, flags=re.S)
    items = []
    for level, hid, plain in toc:
        items.append(
            '<a class="lv%d" href="#%s" data-target="%s">%s</a>'
            % (level, hid, hid, _html.escape(plain))
        )
    return "\n".join(items), toc


def convert(md_path: Path) -> Path:
    md_text = md_path.read_text(encoding="utf-8")
    h1, body_md = extract_first_h1(md_text)

    if "·" in h1:
        hero_title, hero_sub = [p.strip() for p in h1.split("·", 1)]
    else:
        hero_title, hero_sub = h1, ""

    # version / date / reading time
    mver = re.search(r"版本\s*(v[\w.]+)", md_text)
    version = mver.group(1) if mver else "v1"
    mdate = re.search(r"20\d{2}-\d{2}-\d{2}", md_text)
    date = mdate.group(0) if mdate else _dt.date.today().isoformat()
    plain_chars = len(re.sub(r"\s+", "", re.sub(r"[#>*`|\-\[\]()]", "", body_md)))
    minutes = max(1, round(plain_chars / 450))

    md_obj = markdown.Markdown(
        extensions=["extra", "sane_lists", "admonition"],
        output_format="html5",
    )
    body_html = md_obj.convert(body_md)

    # tables: wrap for horizontal scrolling on phones
    body_html = re.sub(
        r"(<table>.*?</table>)",
        r'<div class="table-wrap">\1</div><div class="table-hint">← 左右滑动查看完整表格 →</div>',
        body_html,
        flags=re.S,
    )

    toc_html, toc_entries = build_toc(body_html)

    # external links open in a new tab
    body_html = re.sub(
        r'<a href="(https?://[^"]+)"',
        r'<a href="\1" target="_blank" rel="noopener noreferrer"',
        body_html,
    )

    rel_md = md_path.resolve().relative_to(ROOT).as_posix()
    md_url = GITHUB_BLOB + rel_md

    tpl = Template(PAGE_TEMPLATE)
    out_html = tpl.safe_substitute(
        lang="zh-CN",
        hero_title=_html.escape(hero_title),
        hero_sub=_html.escape(hero_sub),
        kicker="dream_game · 世界观策划案",
        version=_html.escape(version),
        date=_html.escape(date),
        minutes=str(minutes),
        section_count=str(sum(1 for lv, _, _ in toc_entries if lv == 2)),
        toc=toc_html,
        body=body_html,
        md_rel=_html.escape(rel_md),
        md_url=_html.escape(md_url),
        filename=_html.escape(md_path.name),
        generated=_dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / (md_path.stem + ".html")
    out_path.write_text(out_html, encoding="utf-8")
    return out_path


PAGE_TEMPLATE = r"""<!DOCTYPE html>
<html lang="$lang">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#f4ecdc">
<meta name="description" content="$hero_title · $hero_sub —— dream_game 策划案 H5（md 原稿同步生成）">
<title>$hero_title · $hero_sub</title>
<style>
:root{
  --paper:#f4ecdc; --paper-2:#efe4cd; --card:#fffaf0cc; --bar:rgba(244,236,220,.86);
  --ink:#2a1f18; --ink-soft:#5b4a3d; --muted:#8b7765; --line:rgba(70,45,25,.16);
  --accent:#9c2b22; --accent-2:#c99a3d; --gold:#b98a2e;
  --th-bg:#efe2c9; --stripe:#f8f1e2; --hl:#ead8b0;
  --shadow:0 10px 30px rgba(70,45,25,.10);
  --maxw:860px;
}
@media (prefers-color-scheme: dark){
  :root{
    --paper:#171310; --paper-2:#211a15; --card:#221b1599; --bar:rgba(23,19,16,.86);
    --ink:#efe4d2; --ink-soft:#c9bba8; --muted:#9c8c7a; --line:rgba(255,255,255,.12);
    --accent:#e0664f; --accent-2:#d6aa55; --gold:#d6aa55;
    --th-bg:#2b211a; --stripe:#1f1813; --hl:#5a3d25;
    --shadow:0 10px 30px rgba(0,0,0,.35);
  }
}
*{box-sizing:border-box}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{
  margin:0; color:var(--ink); background:var(--paper);
  background-image:
    radial-gradient(1200px 600px at 85% -5%, rgba(201,154,61,.16), transparent 60%),
    radial-gradient(900px 500px at -10% 20%, rgba(156,43,34,.08), transparent 55%),
    repeating-linear-gradient(0deg, rgba(120,90,50,.025) 0 1px, transparent 1px 4px);
  font-family:"PingFang SC","Hiragino Sans GB","Noto Sans SC","Microsoft YaHei",system-ui,-apple-system,sans-serif;
  font-size:16.5px; line-height:1.85; letter-spacing:.01em;
  overflow-x:hidden;
}
a{color:var(--accent)}
#progress{position:fixed;top:0;left:0;height:3px;width:0;background:linear-gradient(90deg,var(--accent),var(--accent-2));z-index:80;transition:width .12s linear}
.topbar{
  position:fixed;top:0;left:0;right:0;height:52px;z-index:70;
  display:flex;align-items:center;justify-content:space-between;gap:10px;
  padding:0 14px;background:var(--bar);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);
  border-bottom:1px solid var(--line);
}
.brand{display:flex;align-items:center;gap:8px;min-width:0;color:var(--ink);text-decoration:none}
.brand .mark{width:22px;height:22px;flex:0 0 auto;border:1.5px solid var(--accent);border-radius:5px;display:grid;place-items:center;font-family:serif;font-size:13px;color:var(--accent);line-height:1;transform:rotate(3deg)}
.brand b{font-family:"Songti SC","STSong","Noto Serif SC","SimSun",serif;font-size:15px;letter-spacing:.06em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.top-actions{display:flex;align-items:center;gap:8px;flex:0 0 auto}
.top-actions button, .top-actions a{
  appearance:none;border:1px solid var(--line);background:var(--card);color:var(--ink-soft);
  border-radius:999px;padding:6px 12px;font-size:13px;line-height:1;cursor:pointer;text-decoration:none;
  font-family:inherit;min-height:32px;display:inline-flex;align-items:center;gap:5px;
}
.top-actions button:active{transform:scale(.97)}
.hero{position:relative;max-width:var(--maxw);margin:0 auto;padding:104px 20px 34px;overflow:hidden}
.hero-art{position:absolute;right:-8%;bottom:-6px;width:min(78vw,600px);opacity:.95;pointer-events:none;z-index:0}
.hero-inner{position:relative;z-index:1}
.kicker{font-size:12px;letter-spacing:.32em;color:var(--accent);font-weight:600;text-transform:uppercase}
.hero h1{font-family:"Songti SC","STSong","Noto Serif SC","SimSun",serif;font-weight:700;font-size:clamp(36px,9.5vw,64px);line-height:1.14;margin:14px 0 10px;letter-spacing:.03em;text-shadow:0 1px 0 rgba(255,255,255,.15)}
.hero .sub{font-size:clamp(14px,3.8vw,17px);color:var(--muted);letter-spacing:.12em}
.hero .tagline{margin:26px 0 0;padding-left:14px;border-left:2px solid var(--accent-2);font-family:"Songti SC","STSong","Noto Serif SC",serif;font-size:clamp(16px,4vw,19px);line-height:1.7;color:var(--ink-soft)}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px}
.chip{font-size:12px;color:var(--ink-soft);border:1px solid var(--line);background:var(--card);border-radius:999px;padding:4px 11px;line-height:1.6}
.hero .scroll-hint{margin-top:26px;font-size:12px;color:var(--muted);letter-spacing:.1em}
.doc{max-width:var(--maxw);margin:0 auto;padding:6px 20px 40px}
.doc h2{
  font-family:"Songti SC","STSong","Noto Serif SC","SimSun",serif;font-size:clamp(22px,5.4vw,30px);
  line-height:1.35;margin:58px 0 16px;padding-top:22px;border-top:1px solid var(--line);
  position:relative;scroll-margin-top:66px;
}
.doc h2::before{content:"";display:inline-block;width:6px;height:.82em;background:var(--accent);margin-right:10px;border-radius:2px;vertical-align:-.06em}
.doc h3{font-family:"Songti SC","STSong","Noto Serif SC","SimSun",serif;font-size:clamp(18px,4.6vw,22px);line-height:1.45;margin:34px 0 10px;color:var(--accent);scroll-margin-top:66px}
.doc p{margin:12px 0}
.doc ul,.doc ol{padding-left:1.3em;margin:10px 0}
.doc li{margin:6px 0}
.doc li>p{margin:4px 0}
.doc strong{font-weight:700;color:var(--ink);background:linear-gradient(transparent 62%,var(--hl) 0);padding:0 2px;border-radius:2px}
.doc blockquote{margin:18px 0;padding:13px 16px;background:var(--card);border-left:3px solid var(--accent-2);border-radius:0 12px 12px 0;color:var(--ink-soft);font-size:.94em;box-shadow:var(--shadow)}
.doc blockquote p{margin:6px 0}
.doc hr{border:none;border-top:1px dashed var(--line);margin:36px 0}
.table-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:16px 0 4px;border:1px solid var(--line);border-radius:12px;background:var(--card);box-shadow:var(--shadow)}
.doc table{border-collapse:collapse;width:100%;min-width:560px;font-size:14px;line-height:1.65}
.doc th{background:var(--th-bg);text-align:left;font-weight:700;white-space:nowrap;color:var(--ink)}
.doc th,.doc td{padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}
.doc tr:last-child td{border-bottom:none}
.doc tr:nth-child(even) td{background:var(--stripe)}
.table-hint{font-size:12px;color:var(--muted);margin:2px 0 18px;padding-left:4px;display:none}
.doc code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.9em;background:var(--th-bg);padding:1px 5px;border-radius:5px}
.doc a{color:var(--accent);text-underline-offset:3px}
.doc-delivery{font-size:12px;color:var(--muted);margin-top:8px}
footer.doc-foot{max-width:var(--maxw);margin:0 auto;padding:26px 20px 56px;border-top:1px solid var(--line);color:var(--muted);font-size:12.5px;line-height:1.9}
footer.doc-foot a{color:var(--ink-soft)}
#toTop{
  position:fixed;right:14px;bottom:18px;width:42px;height:42px;border-radius:50%;
  border:1px solid var(--line);background:var(--card);color:var(--ink);font-size:17px;
  display:grid;place-items:center;opacity:0;pointer-events:none;transform:translateY(8px);
  transition:.2s;z-index:65;cursor:pointer;backdrop-filter:blur(8px);box-shadow:var(--shadow)
}
#toTop.show{opacity:1;pointer-events:auto;transform:none}
#tocOverlay{position:fixed;inset:0;background:rgba(0,0,0,.42);opacity:0;pointer-events:none;transition:.22s;z-index:74}
#tocDrawer{position:fixed;top:0;right:0;bottom:0;width:min(84vw,350px);background:var(--paper);border-left:1px solid var(--line);transform:translateX(102%);transition:transform .26s cubic-bezier(.2,.8,.2,1);z-index:75;display:flex;flex-direction:column;box-shadow:-12px 0 40px rgba(0,0,0,.18)}
body.toc-open #tocOverlay{opacity:1;pointer-events:auto}
body.toc-open #tocDrawer{transform:none}
.toc-head{display:flex;align-items:center;justify-content:space-between;padding:16px 16px 8px}
.toc-head strong{font-family:"Songti SC","STSong","Noto Serif SC",serif;font-size:18px;letter-spacing:.06em}
.toc-head button{appearance:none;border:1px solid var(--line);background:var(--card);color:var(--ink-soft);border-radius:999px;width:34px;height:34px;font-size:16px;cursor:pointer}
.toc-sub{padding:0 18px 8px;font-size:12px;color:var(--muted)}
.toc-list{flex:1;overflow-y:auto;padding:4px 12px 20px;-webkit-overflow-scrolling:touch}
.toc-list a{display:block;text-decoration:none;padding:8px 10px;border-radius:9px;color:var(--ink-soft);font-size:13.5px;line-height:1.5}
.toc-list a.lv2{font-weight:600;color:var(--ink);margin-top:3px}
.toc-list a.lv3{padding-left:24px;font-size:12.5px;color:var(--muted)}
.toc-list a.active{background:var(--th-bg);color:var(--accent)}
.toc-foot{padding:12px 18px calc(16px + env(safe-area-inset-bottom));border-top:1px solid var(--line);font-size:12px;color:var(--muted)}
.toc-foot a{color:var(--ink-soft)}
@media (max-width:560px){
  body{font-size:15.5px;line-height:1.82}
  .hero{padding:92px 18px 26px}
  .doc{padding:2px 16px 34px}
  .doc table{font-size:13px;min-width:520px}
  .doc th,.doc td{padding:8px 10px}
  .table-hint{display:block}
  .hero-art{right:-24%;width:96vw;opacity:.8}
  .top-actions .desk-only{display:none}
}
@media print{
  .topbar,#progress,#toTop,#tocDrawer,#tocOverlay{display:none!important}
  body{background:#fff;color:#111}
  .hero{padding-top:24px}
  .table-wrap{overflow:visible;box-shadow:none}
  .doc table{min-width:0}
}
</style>
</head>
<body>
<div id="progress"></div>

<header class="topbar">
  <a class="brand" href="../index.html" aria-label="文档中心">
    <span class="mark">门</span><b>dream_game · 策划案</b>
  </a>
  <div class="top-actions">
    <a class="desk-only" href="$md_url" target="_blank" rel="noopener">md 原稿</a>
    <button type="button" id="tocBtn" aria-controls="tocDrawer" aria-expanded="false">☰ 目录</button>
  </div>
</header>

<main>
  <section class="hero">
    <svg class="hero-art" viewBox="0 0 1200 420" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
      <defs>
        <linearGradient id="sunG" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="var(--accent-2)" stop-opacity=".55"/>
          <stop offset="1" stop-color="var(--accent)" stop-opacity=".12"/>
        </linearGradient>
        <linearGradient id="mtG" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="var(--ink-soft)" stop-opacity=".20"/>
          <stop offset="1" stop-color="var(--ink-soft)" stop-opacity=".03"/>
        </linearGradient>
      </defs>
      <circle cx="940" cy="104" r="78" fill="url(#sunG)"/>
      <path d="M0 322 L120 262 L228 308 L360 226 L470 300 L600 246 L720 312 L850 244 L980 314 L1110 262 L1200 300 L1200 420 L0 420 Z" fill="url(#mtG)"/>
      <g fill="none" stroke="var(--accent-2)" stroke-opacity=".55" stroke-width="2">
        <path d="M110 158 q40 -22 80 0 q34 -16 66 0"/><path d="M210 122 q30 -16 60 0"/><path d="M520 110 q46 -24 92 0 q30 -14 58 0"/>
      </g>
      <g transform="translate(868 46)" fill="var(--accent)" opacity=".72">
        <rect x="0" y="126" width="14" height="226" rx="2"/>
        <rect x="148" y="126" width="14" height="226" rx="2"/>
        <path d="M-44 124 Q28 100 81 60 Q134 100 206 124 L191 137 Q126 116 81 84 Q36 116 -29 137 Z"/>
        <rect x="-22" y="146" width="206" height="14" rx="2"/>
        <rect x="20" y="168" width="122" height="10" rx="2" opacity=".75"/>
        <path d="M30 178 q0 70 12 120" fill="none" stroke="var(--accent-2)" stroke-width="2" stroke-opacity=".8" stroke-dasharray="4 6"/>
        <path d="M132 178 q0 70 -12 120" fill="none" stroke="var(--accent-2)" stroke-width="2" stroke-opacity=".8" stroke-dasharray="4 6"/>
      </g>
      <path d="M0 382 Q180 340 340 372 T700 366 T1030 376 T1200 356 L1200 420 L0 420 Z" fill="var(--ink)" opacity=".16"/>
    </svg>
    <div class="hero-inner">
      <div class="kicker">$kicker</div>
      <h1>$hero_title</h1>
      <div class="sub">$hero_sub</div>
      <p class="tagline">凡人的终点，是神话的起点。<br>江湖之上，是神话。</p>
      <div class="chips">
        <span class="chip">版本 $version</span>
        <span class="chip">$date</span>
        <span class="chip">md + H5 双版本</span>
        <span class="chip">约 $minutes 分钟</span>
        <span class="chip">$section_count 个章节</span>
      </div>
      <div class="scroll-hint">向下滑动阅读 ↓</div>
    </div>
  </section>

  <article class="doc" id="doc">
$body
  </article>

  <footer class="doc-foot">
    <div>本文档为 <code>$md_rel</code> 的 H5 同步版（手机优先）。规则：所有策划案均保留 md 原稿，每次修改同步更新 H5。</div>
    <div class="doc-delivery">生成时间：$generated · 生成脚本：<code>tools/build_h5.py</code> · 原稿：<a href="$md_url" target="_blank" rel="noopener">$filename</a></div>
  </footer>
</main>

<button id="toTop" type="button" aria-label="回到顶部">↑</button>
<div id="tocOverlay"></div>
<aside id="tocDrawer" aria-label="目录">
  <div class="toc-head">
    <strong>目录</strong>
    <button type="button" id="tocClose" aria-label="关闭目录">✕</button>
  </div>
  <div class="toc-sub">$hero_title · $hero_sub</div>
  <nav class="toc-list" id="tocList">
$toc
  </nav>
  <div class="toc-foot">
    原稿：<a href="$md_url" target="_blank" rel="noopener">$filename</a><br>
    <a href="../index.html">← 返回文档中心</a>
  </div>
</aside>

<script>
(function(){
  var body=document.body, btn=document.getElementById('tocBtn'), drawer=document.getElementById('tocDrawer');
  var overlay=document.getElementById('tocOverlay'), closeBtn=document.getElementById('tocClose');
  var tocLinks=Array.prototype.slice.call(document.querySelectorAll('#tocList a'));
  function setToc(open){
    if(open){body.classList.add('toc-open');btn.setAttribute('aria-expanded','true');}
    else{body.classList.remove('toc-open');btn.setAttribute('aria-expanded','false');}
  }
  btn.addEventListener('click',function(){setToc(!body.classList.contains('toc-open'));});
  closeBtn.addEventListener('click',function(){setToc(false);});
  overlay.addEventListener('click',function(){setToc(false);});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'){setToc(false);}});
  tocLinks.forEach(function(a){a.addEventListener('click',function(){setToc(false);});});

  var progress=document.getElementById('progress'), toTop=document.getElementById('toTop');
  var headings=[];
  tocLinks.forEach(function(a){
    var el=document.getElementById(a.getAttribute('data-target'));
    if(el){headings.push({el:el,link:a});}
  });
  headings.sort(function(a,b){return a.el.offsetTop-b.el.offsetTop;});
  function onScroll(){
    var doc=document.documentElement, top=doc.scrollTop||body.scrollTop;
    var h=doc.scrollHeight-doc.clientHeight;
    progress.style.width=(h>0?(top/h*100):0)+'%';
    if(top>520){toTop.classList.add('show');}else{toTop.classList.remove('show');}
    var current=null;
    for(var i=0;i<headings.length;i++){
      if(headings[i].el.getBoundingClientRect().top<=120){current=headings[i];}else{break;}
    }
    tocLinks.forEach(function(a){a.classList.remove('active');});
    if(current){current.link.classList.add('active');}
  }
  window.addEventListener('scroll',onScroll,{passive:true});
  window.addEventListener('resize',onScroll);
  toTop.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'});});
  onScroll();
})();
</script>
</body>
</html>
"""


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 1
    for arg in argv:
        p = Path(arg)
        if not p.is_absolute():
            p = (Path.cwd() / p).resolve()
        if not p.exists():
            print("skip (not found):", p)
            continue
        out = convert(p)
        print("built:", out.relative_to(ROOT))
        print("  from:", p.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
