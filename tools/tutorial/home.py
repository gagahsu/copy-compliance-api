"""課程首頁：系統介紹、架構、完整路線圖。"""
from common import esc
from tutsite import head, home_js, SIDE_NAME
from course import PHASES, CHAPTERS

N_STEPS = {}  # 由 build2.py 填入：章號 → 步驟數


def card(c):
    side = f'<span class="side {c["side"]}">{SIDE_NAME[c["side"]]}</span>'
    inner = (f'<span class="no">第 {c["no"]} 章</span>{side}<span class="t">{esc(c["title"])}</span>'
             f'<span class="d">{esc(c["desc"])}</span>')
    if c.get("file"):
        return (f'<li><a class="ch-card" href="{c["file"]}" data-progress-key="{c["key"]}" data-total="{N_STEPS[c["no"]]}">'
                f'{inner}<span class="st ready">可以開始 · {N_STEPS[c["no"]]} 步</span></a></li>')
    return f'<li><div class="ch-card planned">{inner}<span class="st">規劃中</span></div></li>'


def build():
    phases = ""
    for i, (name, goal, chs) in enumerate(PHASES, 1):
        phases += (f'<div class="phase"><div class="phase-head"><h3>階段 {i}：{esc(name)}</h3><span>{esc(goal)}</span></div>'
                   f'<ul class="ch-list">{"".join(card(c) for c in chs)}</ul></div>')
    first = PHASES[0][2][0]["file"]
    body = f"""
<div class="page shared"><div class="home">
<header class="hero">
  <div class="eyebrow">copy-compliance · 全端專題教學</div>
  <h1>從零做出「商品文案法規檢核系統」</h1>
  <p class="lead">用 Spring Boot 4.2 與 Angular 19，一章一章做出完整系統：採購人員填商品資料就能產生文案，系統自動標出違反《食品安全衛生管理法》的詞句、給出改寫建議，最後由主管審核。</p>
  <div class="meta"><span><b>對象</b> 學過 Java 與 HTML 基礎、沒做過完整專案</span><span><b>章節</b> {len(CHAPTERS)} 章，前後端交錯</span></div>
  <a class="cta" href="{first}">從第 0 章開始</a>
</header>

<h2 class="section">要做出什麼</h2>
<p class="sub">系統有三種角色，每個人登入後看到的功能不同。</p>
<div class="roles">
  <div><b>採購人員 BUYER</b>建立商品、生成或匯入文案、查看風險標色、採用改寫建議、送審</div>
  <div><b>審核主管 REVIEWER</b>查看送審文案的風險說明，核准或退回並填寫理由</div>
  <div><b>管理員 ADMIN</b>維護品類、法規規則與文案模板，新增品類不需要改程式</div>
</div>
<div class="arch" aria-label="系統架構">
  <div class="node front"><b>Angular 19</b>copy-compliance-web<br>畫面與表單</div><div class="arrow">⇄</div>
  <div class="node back"><b>Spring Boot 4.2</b>copy-compliance-api<br>API、檢核引擎</div><div class="arrow">⇄</div>
  <div class="node"><b>MySQL 8 ＋ LLM</b>資料庫<br>免費 LLM（經 LlmClient）</div>
</div>

<h2 class="section">怎麼使用這份教學</h2>
<div class="howto">
  <div><b>前後端交錯</b>先做後端 API，下一章馬上做用到它的前端畫面</div>
  <div><b>每章先看步驟清單</b>章節開頭列出目標與所有步驟，再一步步完成</div>
  <div><b>對照檢查點</b>每步結尾告訴你應該看到什麼，卡住時展開「常見錯誤」</div>
  <div><b>打勾記錄進度</b>進度只存在你自己的瀏覽器，首頁會顯示每章完成多少</div>
</div>

<h2 class="section">課程路線圖</h2>
<div class="legend"><span class="side back">後端</span>copy-compliance-api<span class="side front">前端</span>copy-compliance-web<span class="side shared">共用</span>兩邊都會用到</div>
{phases}
<footer class="end">規格以 <code>copy-compliance-api/docs/SPEC.md</code> 為準。檢核結果僅供風險提示，不構成法律意見。</footer>
</div></div>"""
    return head("全端專題教學") + body + home_js()
