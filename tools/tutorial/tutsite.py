"""教學網站產生器：課程首頁＋各章頁面。沿用 common.py 的樣式、程式碼區塊與進度腳本。"""
import html
from common import CSS as BASE_CSS, JS as CHAPTER_JS, HEAD, SCRIPTS, esc

EXTRA_CSS = r"""
.page.shared { --accent: #5b5f97; --accent-soft: #ecedf7; }
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) .page.shared { --accent: #a9adf0; --accent-soft: #23243d; }
}
:root[data-theme="dark"] .page.shared { --accent: #a9adf0; --accent-soft: #23243d; }

:root { --back: #0b6b63; --back-soft: #e2f1ee; --front: #3546b8; --front-soft: #e7eafb; --shared: #5b5f97; --shared-soft: #ecedf7; }
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) { --back: #5cc4b8; --back-soft: #173431; --front: #93a2ff; --front-soft: #1e2546; --shared: #a9adf0; --shared-soft: #23243d; }
}
:root[data-theme="dark"] { --back: #5cc4b8; --back-soft: #173431; --front: #93a2ff; --front-soft: #1e2546; --shared: #a9adf0; --shared-soft: #23243d; }

.side { display: inline-block; font-size: 12px; font-weight: 600; letter-spacing: .04em; padding: 1px 9px; border-radius: 999px; white-space: nowrap; }
.side.back { color: var(--back); background: var(--back-soft); }
.side.front { color: var(--front); background: var(--front-soft); }
.side.shared { color: var(--shared); background: var(--shared-soft); }

.toc .home-link { display: inline-block; font-size: 13px; margin-bottom: 14px; text-decoration: none; }
.toc .home-link:hover { text-decoration: underline; }

.overview { background: var(--surface); border: 1px solid var(--line); border-radius: 12px; padding: 18px 20px; margin-top: 28px; }
.overview h2 { font-size: 20px; margin: 0 0 10px; }
.overview ol { margin: 8px 0 0; padding-left: 1.6em; columns: 2; column-gap: 32px; }
.overview ol li { break-inside: avoid; margin: 2px 0; }
@media (max-width: 640px) { .overview ol { columns: 1; } }

.chapter-nav { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 48px; }
.chapter-nav a, .chapter-nav span.disabled { display: block; padding: 14px 16px; border: 1px solid var(--line); border-radius: 10px; background: var(--surface); text-decoration: none; color: var(--fg); min-width: 0; }
.chapter-nav a:hover { border-color: var(--accent); }
.chapter-nav small { display: block; color: var(--muted); font-size: 12px; }
.chapter-nav .next { text-align: right; grid-column: 2; }
.chapter-nav span.disabled { color: var(--muted); }
@media (max-width: 560px) { .chapter-nav { grid-template-columns: 1fr; } .chapter-nav .next { grid-column: 1; } }

/* 首頁 */
.home { max-width: 940px; margin: 0 auto; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); padding-block: 40px 80px; }
.home .hero { border-bottom: 1px solid var(--line); padding-bottom: 28px; }
.home h1 { font-size: clamp(30px, 5.5vw, 44px); }
.home h2.section { font-family: var(--font-display); font-size: 24px; margin: 48px 0 6px; }
.home .sub { color: var(--muted); margin: 0 0 16px; }
.cta { display: inline-block; margin-top: 20px; padding: 10px 20px; border-radius: 8px; background: var(--back); color: var(--surface); text-decoration: none; font-weight: 600; }
.cta:hover { filter: brightness(1.08); }
.cta:focus-visible, .ch-card:focus-visible { outline: 2px solid var(--back); outline-offset: 2px; }
.roles { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin: 16px 0; }
.roles div { background: var(--surface); border: 1px solid var(--line); border-radius: 10px; padding: 12px 14px; font-size: 14.5px; line-height: 1.6; }
.roles b { display: block; font-family: var(--font-display); }
.arch { display: grid; grid-template-columns: 1fr auto 1fr auto 1fr; gap: 8px; align-items: center; margin: 16px 0; }
.arch .node { background: var(--surface); border: 1px solid var(--line); border-radius: 10px; padding: 12px; text-align: center; font-size: 14px; line-height: 1.5; min-width: 0; }
.arch .node b { display: block; font-family: var(--font-display); font-size: 15px; }
.arch .node.back { border-color: var(--back); } .arch .node.back b { color: var(--back); }
.arch .node.front { border-color: var(--front); } .arch .node.front b { color: var(--front); }
.arch .arrow { color: var(--muted); font-family: var(--font-mono); }
@media (max-width: 640px) { .arch { grid-template-columns: 1fr; } .arch .arrow { text-align: center; transform: rotate(90deg); } }
.legend { display: flex; flex-wrap: wrap; gap: 8px 18px; font-size: 14px; color: var(--muted); margin: 8px 0 4px; align-items: center; }
.phase { margin-top: 28px; }
.phase-head { display: flex; align-items: baseline; gap: 12px; flex-wrap: wrap; border-bottom: 1px solid var(--line); padding-bottom: 6px; }
.phase-head h3 { margin: 0; font-size: 18px; }
.phase-head span { color: var(--muted); font-size: 14px; }
.ch-list li { max-width: none; }
.ch-list { list-style: none; padding: 0; margin: 10px 0 0; display: grid; gap: 8px; }
.ch-card { display: grid; grid-template-columns: 4.6em auto minmax(0, 1fr) auto; gap: 4px 14px; align-items: center; padding: 12px 16px; border-radius: 10px; border: 1px solid var(--line); background: var(--surface); color: var(--fg); text-decoration: none; }
a.ch-card:hover { border-color: var(--back); }
.ch-card .no { white-space: nowrap; font-family: var(--font-mono); font-size: 13px; color: var(--muted); font-variant-numeric: tabular-nums; }
.ch-card .t { font-weight: 600; }
.ch-card .d { grid-column: 3 / 4; color: var(--muted); font-size: 14px; line-height: 1.5; }
.ch-card .st { grid-row: 1 / 3; grid-column: 4; font-size: 12.5px; color: var(--muted); text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.ch-card.planned { background: transparent; border-style: dashed; }
.ch-card.planned .t { color: var(--muted); font-weight: 400; }
.ch-card .st.ready { color: var(--ok); font-weight: 600; }
@media (max-width: 560px) {
  .ch-card { grid-template-columns: 4.2em minmax(0, 1fr); }
  .ch-card .side { grid-column: 2; justify-self: start; }
  .ch-card .t, .ch-card .d { grid-column: 2; }
  .ch-card .st { grid-row: auto; grid-column: 2; text-align: left; }
}
.howto { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin: 12px 0; }
.howto div { border-left: 3px solid var(--line); padding: 2px 0 2px 12px; font-size: 14.5px; line-height: 1.6; }
.howto b { display: block; }
"""

CSS = BASE_CSS + EXTRA_CSS

HOME_JS = r"""
(function () {
  document.querySelectorAll('[data-progress-key]').forEach(function (el) {
    var total = Number(el.dataset.total), done = 0;
    try {
      var s = JSON.parse(localStorage.getItem(el.dataset.progressKey) || '{}');
      Object.keys(s).forEach(function (k) { if (s[k]) done++; });
    } catch (e) {}
    var st = el.querySelector('.st');
    if (done >= total) { st.textContent = '已完成'; }
    else if (done > 0) { st.textContent = '進行中 ' + done + ' / ' + total; }
  });
})();
"""

SIDE_NAME = {"back": "後端", "front": "前端", "shared": "共用"}


def head(title):
    return HEAD.format(title=esc(title), css=CSS)


def chapter_page(ch, steps_html, steps, goal_html, prev_ch, next_ch, title):
    """ch: dict(no, side, title, file, key)。steps: [(id, 短標題)]"""
    toc = "".join(f'<li><a href="#{sid}"><span class="n"><span>{i}</span></span><span>{esc(t)}</span></a></li>'
                  for i, (sid, t) in enumerate(steps, 1))
    overview = "".join(f'<li><a href="#{sid}">{esc(t)}</a></li>' for sid, t in steps)
    side = ch["side"]

    def nav_link(c, cls, label):
        if c is None:
            return f'<span class="disabled {cls}"><small>{label}</small>沒有了</span>'
        if not c.get("file"):
            return f'<span class="disabled {cls}"><small>{label}・規劃中</small>第 {c["no"]} 章 {esc(c["title"])}</span>'
        return (f'<a class="{cls}" href="{c["file"]}"><small>{label}・{SIDE_NAME[c["side"]]}</small>'
                f'第 {c["no"]} 章 {esc(c["title"])}</a>')

    nav = (f'<nav class="toc" aria-label="本章步驟"><a class="home-link" href="index.html">← 課程首頁</a>'
           f'<div class="brand">第 {ch["no"]} 章</div><div class="chapter">{esc(ch["title"])}</div>'
           f'<div class="progress"><div class="progress-bar"><span></span></div><div class="progress-text"></div></div>'
           f'<details open><summary>本章步驟</summary><ol>{toc}</ol></details></nav>')
    hero = (f'<header class="hero"><div class="eyebrow"><span class="side {side}">{SIDE_NAME[side]}</span>　第 {ch["no"]} 章</div>'
            f'<h1>{esc(ch["title"])}</h1>{goal_html}'
            f'<div class="overview"><h2>本章步驟</h2><ol>{overview}</ol></div></header>')
    chapter_nav = (f'<div class="chapter-nav">{nav_link(prev_ch, "prev", "上一章")}'
                   f'{nav_link(next_ch, "next", "下一章")}</div>')
    return (head(title) + f'<div class="page {side}" data-progress-key="{ch["key"]}"><div class="layout">{nav}'
            f'<main>{hero}{steps_html}{chapter_nav}</main></div></div>' + SCRIPTS.format(js=CHAPTER_JS))


def step(sid, no, title, body):
    return (f'<section class="step" id="{sid}"><div class="step-head"><span class="step-no">步驟 {no}</span>'
            f'<h2>{title}</h2></div>{body}'
            f'<label class="done-toggle"><input type="checkbox" data-step="{sid}"> 我完成這個步驟了</label></section>')


def points(*items):
    """「重點」提示框：每點一句話。"""
    lis = "".join(f"<li>{i}</li>" for i in items)
    return f'<div class="box note"><span class="label">重點</span><ul class="plain">{lis}</ul></div>'


def home_js():
    return f"<script>{HOME_JS}</script>"
