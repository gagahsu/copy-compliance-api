"""教學網頁產生器的共用部分：樣式、腳本、程式碼區塊與版型。"""
import html
import pathlib
import re

CSS = r"""
/* 版型：左側章節目錄（桌機 sticky）＋右側閱讀欄 760px；手機時目錄收進頂部 */
:root {
  --bg: #f4f7f6;
  --surface: #ffffff;
  --fg: #16201e;
  --muted: #566563;
  --line: #d6dfdc;
  --accent: #0b6b63;
  --accent-soft: #e2f1ee;
  --code-bg: #12201f;
  --code-fg: #e4ecea;
  --code-line: #2a3b39;
  --ok: #1d7a3e;
  --ok-soft: #e5f4ea;
  --warn: #b42318;
  --warn-soft: #fbeae8;
  --why: #8a5a00;
  --why-soft: #fbf1dc;
  --hl-kw: #7fd1c7;
  --hl-str: #f2c879;
  --hl-com: #8a9e9b;
  --hl-type: #9ec5ff;
  --hl-num: #f4a17c;
  --hl-attr: #d4a5ff;
  --font-body: "IBM Plex Sans", "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", system-ui, sans-serif;
  --font-display: "Space Grotesk", "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, "SFMono-Regular", Consolas, monospace;
}
.page.front {
  --accent: #3546b8;
  --accent-soft: #e7eafb;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #0f1716; --surface: #16211f; --fg: #e3ebe9; --muted: #9aaba8; --line: #2a3936;
    --accent: #5cc4b8; --accent-soft: #173431; --code-bg: #0a1211; --code-fg: #dfe8e6; --code-line: #22312f;
    --ok: #6fd28f; --ok-soft: #15301f; --warn: #ff8a7a; --warn-soft: #3a1a17; --why: #f0c060; --why-soft: #352a12;
    color-scheme: dark;
  }
  :root:not([data-theme="light"]) .page.front { --accent: #93a2ff; --accent-soft: #1e2546; }
}
:root[data-theme="dark"] {
  --bg: #0f1716; --surface: #16211f; --fg: #e3ebe9; --muted: #9aaba8; --line: #2a3936;
  --accent: #5cc4b8; --accent-soft: #173431; --code-bg: #0a1211; --code-fg: #dfe8e6; --code-line: #22312f;
  --ok: #6fd28f; --ok-soft: #15301f; --warn: #ff8a7a; --warn-soft: #3a1a17; --why: #f0c060; --why-soft: #352a12;
  color-scheme: dark;
}
:root[data-theme="dark"] .page.front { --accent: #93a2ff; --accent-soft: #1e2546; }

* { box-sizing: border-box; }
html { scroll-behavior: smooth; scroll-padding-top: 16px; }
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
body {
  background: var(--bg); color: var(--fg);
  font-family: var(--font-body); font-size: 16px; line-height: 1.75;
}
.layout {
  display: grid; grid-template-columns: 270px minmax(0, 1fr); gap: 48px;
  max-width: 1160px; margin: 0 auto;
  padding-left: max(16px, env(safe-area-inset-left, 0px));
  padding-right: max(16px, env(safe-area-inset-right, 0px));
  padding-block: 32px 80px;
}
nav.toc {
  position: sticky; top: calc(env(safe-area-inset-top, 0px) + 16px);
  align-self: start; max-height: calc(100vh - 32px); overflow-y: auto;
  font-size: 14px; line-height: 1.5;
}
.toc .brand { font-family: var(--font-display); font-weight: 700; font-size: 15px; color: var(--accent); letter-spacing: .02em; }
.toc .chapter { color: var(--muted); font-size: 13px; margin-top: 2px; }
.progress { margin: 16px 0 12px; }
.progress-bar { height: 6px; border-radius: 3px; background: var(--line); overflow: hidden; }
.progress-bar span { display: block; height: 100%; width: 0; background: var(--accent); transition: width .3s; }
.progress-text { font-size: 12px; color: var(--muted); margin-top: 6px; font-variant-numeric: tabular-nums; }
.toc ol { list-style: none; margin: 0; padding: 0; display: grid; gap: 2px; }
.toc a {
  display: flex; gap: 10px; align-items: baseline; padding: 5px 8px; border-radius: 6px;
  color: var(--fg); text-decoration: none;
}
.toc a:hover { background: var(--accent-soft); }
.toc a .n { font-family: var(--font-mono); font-size: 12px; color: var(--muted); min-width: 1.6em; font-variant-numeric: tabular-nums; }
.toc a.done .n::before { content: "✓"; color: var(--ok); }
.toc a.done .n span { display: none; }
.toc details summary { display: none; }

main { min-width: 0; max-width: 780px; }
header.hero { padding-bottom: 28px; border-bottom: 1px solid var(--line); margin-bottom: 8px; }
.eyebrow { font-family: var(--font-mono); font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: var(--accent); }
h1 { font-family: var(--font-display); font-size: clamp(28px, 5vw, 40px); line-height: 1.25; margin: 8px 0 12px; text-wrap: balance; }
.lead { font-size: 18px; color: var(--muted); margin: 0; }
.meta { display: flex; flex-wrap: wrap; gap: 8px 20px; margin-top: 18px; font-size: 14px; color: var(--muted); }
.meta b { color: var(--fg); font-weight: 600; }

section.step { padding-top: 44px; }
.step-head { display: flex; align-items: baseline; gap: 14px; flex-wrap: wrap; }
.step-no {
  font-family: var(--font-mono); font-size: 13px; color: var(--accent);
  border: 1px solid var(--accent); border-radius: 999px; padding: 1px 10px; font-variant-numeric: tabular-nums;
}
h2 { font-family: var(--font-display); font-size: 26px; line-height: 1.35; margin: 0; text-wrap: balance; flex: 1 1 280px; }
h3 { font-family: var(--font-display); font-size: 19px; margin: 28px 0 8px; }
p, li { max-width: 68ch; }
a { color: var(--accent); }
code { font-family: var(--font-mono); font-size: .88em; background: var(--accent-soft); padding: 1px 5px; border-radius: 4px; overflow-wrap: anywhere; }
kbd { font-family: var(--font-mono); font-size: .85em; border: 1px solid var(--line); border-bottom-width: 2px; border-radius: 4px; padding: 0 5px; background: var(--surface); }

figure.code { margin: 16px 0; border-radius: 10px; overflow: hidden; background: var(--code-bg); border: 1px solid var(--code-line); }
figure.code figcaption {
  display: flex; justify-content: space-between; align-items: center; gap: 12px;
  padding: 7px 10px 7px 14px; border-bottom: 1px solid var(--code-line);
  font-family: var(--font-mono); font-size: 12.5px; color: var(--hl-com);
}
figure.code figcaption .path { color: var(--code-fg); overflow-wrap: anywhere; }
figure.code figcaption .tag { color: var(--hl-com); margin-right: 8px; }
button.copy {
  font: inherit; font-size: 12px; color: var(--code-fg); background: transparent;
  border: 1px solid var(--code-line); border-radius: 6px; padding: 2px 10px; cursor: pointer; flex-shrink: 0;
}
button.copy:hover { border-color: var(--hl-com); }
button.copy:focus-visible, .done-toggle input:focus-visible, .toc a:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
figure.code pre { margin: 0; padding: 14px 16px; overflow-x: auto; }
figure.code code {
  background: none; padding: 0; color: var(--code-fg); font-size: 13.5px; line-height: 1.65;
  overflow-wrap: normal; white-space: pre; display: block;
}
.hljs-keyword, .hljs-built_in, .hljs-literal, .hljs-selector-tag { color: var(--hl-kw); }
.hljs-string, .hljs-template-string, .hljs-regexp { color: var(--hl-str); }
.hljs-comment, .hljs-quote, .hljs-meta .hljs-comment { color: var(--hl-com); font-style: italic; }
.hljs-title, .hljs-title.class_, .hljs-type, .hljs-name, .hljs-selector-class { color: var(--hl-type); }
.hljs-number, .hljs-variable, .hljs-template-variable { color: var(--hl-num); }
.hljs-meta, .hljs-attr, .hljs-attribute, .hljs-property, .hljs-symbol, .hljs-section { color: var(--hl-attr); }

.box { border-radius: 10px; padding: 12px 16px; margin: 16px 0; border: 1px solid; }
.box > :first-child { margin-top: 0; }
.box > :last-child { margin-bottom: 0; }
.box .label { display: block; font-family: var(--font-display); font-weight: 700; font-size: 14px; letter-spacing: .04em; margin-bottom: 2px; }
.box.why { background: var(--why-soft); border-color: color-mix(in srgb, var(--why) 35%, transparent); }
.box.why .label { color: var(--why); }
.box.check { background: var(--ok-soft); border-color: color-mix(in srgb, var(--ok) 35%, transparent); }
.box.check .label { color: var(--ok); }
.box.warn { background: var(--warn-soft); border-color: color-mix(in srgb, var(--warn) 35%, transparent); }
.box.warn .label { color: var(--warn); }
.box.note { background: var(--accent-soft); border-color: color-mix(in srgb, var(--accent) 30%, transparent); }
.box.note .label { color: var(--accent); }

details.trouble { border: 1px solid var(--line); border-radius: 10px; margin: 12px 0; background: var(--surface); }
details.trouble summary { cursor: pointer; padding: 10px 14px; font-weight: 600; }
details.trouble summary::marker { color: var(--warn); }
details.trouble > div { padding: 0 16px 8px; border-top: 1px solid var(--line); }

.table-wrap { overflow-x: auto; margin: 16px 0; }
table { border-collapse: collapse; width: 100%; font-size: 14.5px; }
th, td { text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--line); vertical-align: top; }
th { font-weight: 600; color: var(--muted); font-size: 13px; letter-spacing: .03em; }

.flow { display: flex; flex-wrap: wrap; align-items: stretch; gap: 8px; margin: 20px 0; }
.flow .node {
  flex: 1 1 120px; min-width: 0; background: var(--surface); border: 1px solid var(--line); border-radius: 10px;
  padding: 10px 12px; font-size: 14px; line-height: 1.45;
}
.flow .node b { display: block; font-family: var(--font-display); color: var(--accent); font-size: 15px; }
.flow .node span { color: var(--muted); font-size: 13px; }
.flow .arrow { align-self: center; color: var(--muted); font-family: var(--font-mono); }

.tree { font-family: var(--font-mono); font-size: 13.5px; line-height: 1.6; background: var(--surface); border: 1px solid var(--line); border-radius: 10px; padding: 12px 16px; overflow-x: auto; white-space: pre; }
.tree .new { color: var(--accent); font-weight: 600; }
.tree .c { color: var(--muted); }

.roadmap { list-style: none; padding: 0; margin: 16px 0; display: grid; gap: 6px; }
.roadmap li { display: flex; gap: 12px; align-items: baseline; padding: 8px 12px; border-radius: 8px; border: 1px solid var(--line); background: var(--surface); max-width: none; }
.roadmap li .ch { font-family: var(--font-mono); font-size: 12px; color: var(--muted); min-width: 3.2em; }
.roadmap li .t { flex: 1; min-width: 0; }
.roadmap li .s { font-size: 12px; padding: 1px 8px; border-radius: 999px; border: 1px solid var(--line); color: var(--muted); white-space: nowrap; }
.roadmap li.now { border-color: var(--accent); background: var(--accent-soft); }
.roadmap li.now .s { border-color: var(--accent); color: var(--accent); font-weight: 600; }

.done-toggle { display: inline-flex; gap: 8px; align-items: center; margin-top: 18px; font-size: 14px; color: var(--muted); cursor: pointer; user-select: none; }
.done-toggle input { width: 18px; height: 18px; accent-color: var(--ok); }
.shot { margin: 16px 0; border: 1px solid var(--line); border-radius: 10px; overflow: hidden; }
.shot img { display: block; width: 100%; height: auto; }
.shot figcaption { font-size: 13px; color: var(--muted); padding: 8px 12px; border-top: 1px solid var(--line); background: var(--surface); }
ol.plain, ul.plain { padding-left: 1.4em; }
ol.plain li, ul.plain li { margin: 4px 0; }
footer.end { margin-top: 56px; padding-top: 20px; border-top: 1px solid var(--line); font-size: 14px; color: var(--muted); }

@media (max-width: 900px) {
  .layout { grid-template-columns: minmax(0, 1fr); gap: 0; padding-block: 16px 64px; }
  nav.toc { position: static; max-height: none; overflow: visible; margin-bottom: 8px; border-bottom: 1px solid var(--line); padding-bottom: 12px; }
  .toc details summary { display: block; cursor: pointer; font-weight: 600; padding: 6px 0; }
  .toc details:not([open]) ol { display: none; }
}
@media (min-width: 901px) {
  .toc details > ol { display: grid; }
}
"""

JS = r"""
(function () {
  // 手機版：步驟目錄預設收合
  if (window.matchMedia('(max-width: 900px)').matches) {
    var d = document.querySelector('.toc details'); if (d) d.open = false;
  }
  // 複製按鈕
  document.querySelectorAll('button.copy').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var code = btn.closest('figure').querySelector('code').innerText;
      var done = function () { btn.textContent = '已複製'; setTimeout(function () { btn.textContent = '複製'; }, 1500); };
      try {
        navigator.clipboard.writeText(code).then(done, function () { selectCode(btn); });
      } catch (e) { selectCode(btn); }
    });
  });
  function selectCode(btn) {
    var el = btn.closest('figure').querySelector('code');
    var range = document.createRange(); range.selectNodeContents(el);
    var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(range);
    btn.textContent = '請按 Ctrl+C';
  }

  // 進度（只存在自己的瀏覽器）
  var KEY = document.querySelector('.page').dataset.progressKey;
  var state = {};
  try { state = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { state = {}; }
  var boxes = Array.prototype.slice.call(document.querySelectorAll('.done-toggle input'));
  function render() {
    var done = 0;
    boxes.forEach(function (b) {
      var id = b.dataset.step; b.checked = !!state[id];
      var link = document.querySelector('.toc a[href="#' + id + '"]');
      if (link) link.classList.toggle('done', b.checked);
      if (b.checked) done++;
    });
    var bar = document.querySelector('.progress-bar span');
    if (bar) bar.style.width = (boxes.length ? done / boxes.length * 100 : 0) + '%';
    var txt = document.querySelector('.progress-text');
    if (txt) txt.textContent = '已完成 ' + done + ' / ' + boxes.length + ' 個步驟';
  }
  boxes.forEach(function (b) {
    b.addEventListener('change', function () {
      state[b.dataset.step] = b.checked;
      try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
      render();
    });
  });
  render();

  // 語法上色（CDN 載入失敗時就維持純文字）
  if (window.hljs) {
    document.querySelectorAll('figure.code code[class*="language-"]').forEach(function (el) { window.hljs.highlightElement(el); });
  }
})();
"""

HEAD = """<title>{title}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600&family=JetBrains+Mono:wght@400;600&family=Noto+Sans+TC:wght@400;600;700&family=Space+Grotesk:wght@600;700&display=swap">
<style>{css}</style>
"""

SCRIPTS = """<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/groovy.min.js"></script>
<script>{js}</script>
"""


def esc(s):
    return html.escape(s, quote=False)


def code(content, lang, path=None, tag=None):
    """產生一個程式碼區塊。path 是檔案路徑（顯示在標題列），tag 是說明（例如「終端機」）。"""
    content = content.rstrip("\n")
    cap = ""
    if tag:
        cap += f'<span class="tag">{esc(tag)}</span>'
    if path:
        cap += f'<span class="path">{esc(path)}</span>'
    return (f'<figure class="code"><figcaption><span>{cap}</span>'
            f'<button class="copy" type="button">複製</button></figcaption>'
            f'<pre><code class="language-{lang}">{esc(content)}</code></pre></figure>')


def file_block(repo, rel, lang, display=None):
    text = (pathlib.Path(repo) / rel).read_text(encoding="utf-8")
    return code(text, lang, path=display or rel)


def term(cmds, tag="終端機"):
    return code(cmds, "bash", tag=tag)


def step(sid, no, title, body):
    return (f'<section class="step" id="{sid}"><div class="step-head"><span class="step-no">步驟 {no}</span>'
            f'<h2>{title}</h2></div>{body}'
            f'<label class="done-toggle"><input type="checkbox" data-step="{sid}"> 我完成這個步驟了</label></section>')


def box(kind, label, inner):
    return f'<div class="box {kind}"><span class="label">{label}</span>{inner}</div>'


def trouble(summary, inner):
    return f'<details class="trouble"><summary>{summary}</summary><div>{inner}</div></details>'


def page(title, body_class, progress_key, brand, chapter, steps, hero, footer):
    toc_items = "".join(
        f'<li><a href="#{sid}"><span class="n"><span>{no}</span></span><span>{short}</span></a></li>'
        for sid, no, short in steps)
    head = HEAD.format(title=esc(title), css=CSS)
    nav = (f'<nav class="toc" aria-label="本章步驟"><div class="brand">{brand}</div><div class="chapter">{chapter}</div>'
           f'<div class="progress"><div class="progress-bar"><span></span></div><div class="progress-text"></div></div>'
           f'<details open><summary>本章步驟</summary><ol>{toc_items}</ol></details></nav>')
    return (head + f'<div class="page {body_class}" data-progress-key="{progress_key}"><div class="layout">{nav}'
            f'<main>{hero}{{BODY}}{footer}</main></div></div>' + SCRIPTS.format(js=JS))


def standalone(fragment):
    """repo 內的版本：補上完整 HTML 骨架，直接用瀏覽器打開也能正常顯示。"""
    head, rest = fragment.split('<div class="page', 1)
    return ('<!doctype html>\n<html lang="zh-Hant">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<style>[hidden]{display:none!important}body{margin:0}img{max-width:100%}</style>\n'
            + head + '</head>\n<body>\n<div class="page' + rest + '\n</body>\n</html>\n')
