"""前端第 5、6、8、10、13、14、16、18 章。程式碼都取自該章完成時的 commit。"""
from common import term, trouble
from gitsrc import WEB, Snap, check, shot, warn
from tutsite import points

A = "src/app"
TEST = term("npm test -- --watch=false")


# ───────────────────────── 第 5 章 登入頁、Token 與攔截器 ─────────────────────────
W5 = Snap(WEB, "feat: 登入頁、Token 與 HTTP 攔截器")
CH5_GOAL = """<p class="lead">做出登入頁：登入後把 token 存在 <code>sessionStorage</code>，之後每個 API 請求自動帶上 token；錯誤由攔截器統一顯示中文訊息。</p>
""" + shot("login.png", "登入頁（/login）") + """
<div class="meta"><span><b>預計時間</b> 2 小時</span><span><b>先完成</b> 後端第 4 章</span><span><b>對應 SPEC</b> 前端 4.1、第 7 節</span></div>"""

CH5 = [
    ("models", "API 型別", W5.add(f"{A}/core/api/models.ts", "typescript", "在最後加入") + points(
        "<code>Role</code> 用字串聯集型別 <code>'BUYER' | 'REVIEWER' | 'ADMIN'</code>，打錯字 TypeScript 會提醒。",
        "<code>ErrorResponse</code> 對應後端第 3 章的統一錯誤格式。")),

    ("auth", "AuthApiService 與 AuthService", W5.f(f"{A}/core/api/auth-api.service.ts", "typescript") +
     W5.f(f"{A}/core/auth/auth.service.ts", "typescript") + points(
        "HTTP 放在 <code>core/api</code>（AuthApiService），登入狀態放在 <code>core/auth</code>（AuthService），各做一件事。",
        "token 存 <code>sessionStorage</code>：關掉分頁就登出；重新整理頁面時用 <code>ensureUser()</code> 重新取得使用者。",
        "<code>switchMap</code>：等登入完成，再接著呼叫 <code>/auth/me</code>。")),

    ("interceptors", "HTTP 攔截器", W5.f(f"{A}/core/auth/auth.interceptor.ts", "typescript") +
     W5.f(f"{A}/core/notify/notification.service.ts", "typescript") +
     W5.f(f"{A}/core/http/error-messages.ts", "typescript") + W5.f(f"{A}/core/http/error.interceptor.ts", "typescript") + points(
        "攔截器就像每個請求都要經過的關卡：一個負責加 token，一個負責處理錯誤。",
        "401 時清除登入狀態並導回登入頁；登入 API 本身的 401 交給登入頁顯示「帳號或密碼錯誤」。",
        "處理完仍把錯誤丟回去，元件才能做自己的事（例如顯示表單欄位錯誤）。")),

    ("config", "註冊攔截器", W5.f(f"{A}/app.config.ts", "typescript", "修改") + W5.add("src/styles.scss", "scss", "在最後加入") + points(
        "<code>withComponentInputBinding()</code>：網址參數（例如 <code>:id</code>）可以直接用 <code>input()</code> 取得，之後章節會用到。")),

    ("login", "登入頁", W5.f(f"{A}/features/auth/login/login.component.ts", "typescript") +
     W5.f(f"{A}/features/auth/login/login.component.html", "xml") + W5.f(f"{A}/features/auth/login/login.component.scss", "scss") + points(
        "Reactive Forms：欄位與驗證規則寫在 TypeScript，樣板用 <code>formControlName</code> 綁定。",
        "<code>nonNullable</code> 讓欄位的值不會是 null，型別比較好處理。")),

    ("routes", "加上登入路由", W5.f(f"{A}/app.routes.ts", "typescript", "修改")),

    ("test", "測試", W5.f(f"{A}/core/auth/auth.service.spec.ts", "typescript") + W5.f(f"{A}/core/http/error.interceptor.spec.ts", "typescript") +
     W5.f(f"{A}/features/auth/login/login.component.spec.ts", "typescript") + TEST + check("<p>全部通過。</p>")),

    ("run", "試試看", term("npm start") + check("""<p>打開 <a href="http://localhost:4200/login" target="_blank" rel="noopener">http://localhost:4200/login</a>，用 <code>buyer@example.com</code>／<code>buyer123</code> 登入後會到品類頁。F12 → Network 可以看到請求帶著 <code>Authorization: Bearer …</code>。</p>
<p>輸入錯誤密碼會看到「帳號或密碼錯誤」。</p>""") +
     trouble("登入後品類頁顯示錯誤", "<p>後端還在第 1 章的版本（沒有登入 API），請先完成後端第 4 章並重新啟動後端。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/login
git add .
git commit -m "feat: 登入頁、Token 與 HTTP 攔截器"
git push -u origin feature/login""")),
]


# ───────────────────────── 第 6 章 路由守衛與角色選單 ─────────────────────────
W6 = Snap(WEB, "feat: 路由守衛與依角色顯示選單")
CH6_GOAL = """<p class="lead">沒登入不能進系統；不同角色看到不同選單；直接輸入沒有權限的網址會被擋下來。</p>
<div class="table-wrap"><table>
<tr><th>選單</th><th>BUYER</th><th>REVIEWER</th><th>ADMIN</th></tr>
<tr><td>商品、我的文案</td><td>✓</td><td></td><td>✓</td></tr>
<tr><td>待審核</td><td></td><td>✓</td><td>✓</td></tr>
<tr><td>後台：品類、法規規則、文案模板</td><td></td><td></td><td>✓</td></tr>
</table></div>
<div class="meta"><span><b>預計時間</b> 1.5 小時</span><span><b>對應 SPEC</b> 前端第 2、3 節</span></div>"""

CH6 = [
    ("guards", "路由守衛", W6.f(f"{A}/core/auth/auth.guards.ts", "typescript") + points(
        "Angular 19 用函式寫守衛（<code>CanActivateFn</code>），不用再寫 class。",
        "回傳 <code>UrlTree</code> 代表「改導到這個網址」。",
        "守衛只是讓畫面體驗更好，真正的權限由後端的 <code>@PreAuthorize</code> 決定。")),

    ("layout", "外框與選單", W6.f(f"{A}/core/layout/menu.ts", "typescript") + W6.f(f"{A}/core/layout/layout.component.ts", "typescript") +
     W6.f(f"{A}/core/layout/layout.component.html", "xml") + W6.f(f"{A}/core/layout/layout.component.scss", "scss") + points(
        "選單項目與可見角色寫成資料（<code>MENU_ITEMS</code>），用 <code>computed</code> 依目前角色過濾。",
        "<code>routerLinkActive</code> 會幫目前所在的選單加上 class。")),

    ("pages", "無權限頁與找不到頁面", W6.f(f"{A}/features/forbidden/forbidden.component.ts", "typescript") +
     W6.f(f"{A}/features/not-found/not-found.component.ts", "typescript") + points(
        "內容很短的元件可以把樣板直接寫在 <code>template</code>，不用另開 html 檔。")),

    ("routes", "重新整理路由", W6.f(f"{A}/app.routes.ts", "typescript", "改寫") + W6.f(f"{A}/app.component.ts", "typescript", "改寫") + """
<p>刪除 <code>app.component.html</code> 與 <code>app.component.scss</code>：標題列已經搬到 LayoutComponent。</p>
""" + points(
        "登入頁在外框之外；其他頁面放在 LayoutComponent 的 children，先經過 <code>authGuard</code>。",
        "首頁用 <code>redirectTo</code> 函式依角色導向（Angular 18 起支援）。",
        "<code>**</code> 放最後：前面都沒對到才顯示「找不到頁面」。") +
     warn("<p>這一章結束時，採購人員的首頁 <code>/copies</code> 還沒做（第 13 章），所以會看到「找不到頁面」，這是正常的。</p>")),

    ("test", "測試", W6.f(f"{A}/core/auth/auth.guards.spec.ts", "typescript") + W6.f(f"{A}/core/layout/layout.component.spec.ts", "typescript") +
     W6.f(f"{A}/app.component.spec.ts", "typescript", "改寫") + TEST + check("<p>全部通過。</p>")),

    ("run", "試試看", check("""<ul class="plain">
<li>沒登入直接打開 <code>/admin/categories</code> → 被導到登入頁。</li>
<li>用 admin 登入 → 左側有 6 個選單。</li>
<li>用 buyer 登入後輸入 <code>/admin/categories</code> → 顯示「無權限」。</li>
</ul>""")),

    ("commit", "提交到 Git", term("""git checkout -b feature/guards
git add .
git commit -m "feat: 路由守衛與依角色顯示選單"
git push -u origin feature/guards""")),
]


# ───────────────────────── 第 8 章 商品表單 ─────────────────────────
W8 = Snap(WEB, "feat: 商品列表與商品表單")
PR = f"{A}/features/products"
CH8_GOAL = """<p class="lead">商品列表與商品表單：動態增減賣點、驗證規則和後端一致，後端回傳的欄位錯誤顯示在對應欄位。品類與通路選項都從 API 取得。</p>
""" + shot("product-form.png", "商品表單（/products/new）") + """
<div class="meta"><span><b>預計時間</b> 2～3 小時</span><span><b>先完成</b> 後端第 7 章</span><span><b>對應 SPEC</b> 前端 4.2</span></div>"""

CH8 = [
    ("models", "型別與 service", W8.add(f"{A}/core/api/models.ts", "typescript", "在最後加入") +
     W8.f(f"{A}/core/api/product.service.ts", "typescript") + W8.f(f"{A}/core/api/template.service.ts", "typescript") + points(
        "查詢參數用 <code>HttpParams</code> 組，不要自己拼網址字串。")),

    ("form-errors", "後端欄位錯誤 → 表單", W8.f(f"{A}/core/http/form-errors.ts", "typescript") + points(
        "後端 <code>VALIDATION_ERROR</code> 的 <code>details</code> 是「欄位 → 訊息」，欄位名稱和表單的 control 名稱相同，所以可以直接對應。",
        "樣板用 <code>control.getError('server')</code> 顯示。")),

    ("list", "商品列表", W8.f(f"{PR}/product-list/product-list.component.ts", "typescript") +
     W8.f(f"{PR}/product-list/product-list.component.html", "xml") + points(
        "<code>mat-paginator</code> 的 page 從 0 開始，和後端一致。")),

    ("form", "商品表單", W8.f(f"{PR}/product-form/product-form.component.ts", "typescript") +
     W8.f(f"{PR}/product-form/product-form.component.html", "xml") + W8.f(f"{PR}/product-form/product-form.component.scss", "scss") + points(
        "賣點用 <code>FormArray</code>：可以 <code>push</code>、<code>removeAt</code>，最多 5 點。",
        "通路選項 = 該品類「啟用中模板」的通路，換品類時重新載入；前端不寫死任何通路或品類。",
        "新增與編輯共用同一個元件，用網址有沒有 <code>:id</code> 判斷。")),

    ("routes", "路由與共用樣式", W8.f(f"{A}/app.routes.ts", "typescript", "修改") + W8.add("src/styles.scss", "scss", "在最後加入")),

    ("test", "測試", W8.f(f"{PR}/product-form/product-form.component.spec.ts", "typescript") + TEST + check("<p>全部通過。</p>")),

    ("run", "試試看", check("""<p>buyer 登入 → 商品 → 新增商品。不填品名按儲存會顯示「請輸入品名」；賣點按到第 5 點後「新增賣點」變成不能按；儲存成功後出現「用模板生成文案／匯入現成文案」（第 13 章才會做這兩頁）。</p>""")),

    ("commit", "提交到 Git", term("""git checkout -b feature/product-form
git add .
git commit -m "feat: 商品列表與商品表單"
git push -u origin feature/product-form""")),
]


# ───────────────────────── 第 10 章 風險標色元件 ─────────────────────────
W10 = Snap(WEB, "feat: 風險標色元件與共用元件")
SH = f"{A}/shared"
CH10_GOAL = """<p class="lead">做出前端最關鍵的元件 <code>cc-highlighted-text</code>：依後端的 findings 把文案切成片段，風險片段依等級標色。位置是 UTF-16 index，含 emoji 也不能錯位。</p>
<div class="table-wrap"><table>
<tr><th>等級</th><th>標色</th><th>文字標籤</th></tr>
<tr><td>HIGH</td><td>紅色底</td><td>高風險：涉及醫療效能，必須修改</td></tr>
<tr><td>MEDIUM</td><td>橘色底</td><td>中風險：可能不實、誇張或易生誤解，建議修改</td></tr>
<tr><td>HINT</td><td>黃色波浪底線</td><td>提示：需備妥佐證資料</td></tr>
</table></div>
<div class="meta"><span><b>預計時間</b> 2 小時</span><span><b>對應 SPEC</b> 前端 5.1、第 6 節</span></div>"""

CH10 = [
    ("models", "型別與顯示文字", W10.add(f"{A}/core/api/models.ts", "typescript", "在最後加入") + W10.f(f"{SH}/labels.ts", "typescript") + points(
        "風險等級與狀態的中文是畫面用語（前端 SPEC 第 6 節），不是法規內容，可以放在前端。")),

    ("segments", "切割規則", W10.f(f"{SH}/highlighted-text/segments.ts", "typescript") + points(
        "<code>slice</code> 用的是 UTF-16 index，和後端 Java 一樣。",
        "不要用 <code>Array.from(text)</code> 或 <code>[...text]</code>：它們以「字」為單位，emoji 會被算成 1，位置就錯了。",
        "把切割寫成純函式，不用啟動元件就能測試。")),

    ("component", "標色元件", W10.f(f"{SH}/highlighted-text/highlighted-text.component.ts", "typescript") +
     W10.f(f"{SH}/highlighted-text/highlighted-text.component.html", "xml") +
     W10.f(f"{SH}/highlighted-text/highlighted-text.component.scss", "scss") + points(
        "片段用樣板插值 <code>{{ segment.text }}</code> 輸出，不用 <code>innerHTML</code>，文案裡的 HTML 不會被執行。",
        "換行用 CSS <code>white-space: pre-wrap</code> 呈現；樣板刻意寫在同一行，避免多出空白。",
        "風險片段是 <code>&lt;button&gt;</code>，可以用鍵盤操作，也有文字標籤（顏色不是唯一的辨識方式）。")),

    ("shared", "其他共用元件", W10.f(f"{SH}/risk-badge/risk-badge.component.ts", "typescript") +
     W10.f(f"{SH}/status-badge/status-badge.component.ts", "typescript") +
     W10.f(f"{SH}/disclaimer/disclaimer.component.ts", "typescript") +
     W10.f(f"{SH}/confirm-dialog/confirm-dialog.component.ts", "typescript") + W10.add("src/styles.scss", "scss", "在最後加入") + points(
        "風險顏色定義成 CSS 變數，標色元件與風險標籤共用。",
        "確認對話框之後用在「退回必填理由」。")),

    ("test", "測試", W10.f(f"{SH}/highlighted-text/highlighted-text.component.spec.ts", "typescript") + points(
        "CLAUDE.md 規定的情境：多筆不重疊、相鄰、含 emoji 與全形字、空 findings。另外測了重疊、點擊與 XSS。") +
     TEST + check("<p>全部通過。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/highlighted-text
git add .
git commit -m "feat: 風險標色元件與共用元件"
git push -u origin feature/highlighted-text""")),
]


# ───────────────────────── 第 13 章 新增文案與文案編輯器 ─────────────────────────
W13 = Snap(WEB, "feat: 新增文案（生成與匯入）與文案編輯器")
CP = f"{A}/features/copies"
CH13_GOAL = """<p class="lead">前端最核心的頁面：新增文案（生成或匯入）、文案編輯器（標色檢視、檢核結果、編輯成新版本、一鍵採用建議）、我的文案列表。</p>
""" + shot("copy-editor.png", "文案編輯器（/copies/:id）：左邊標色、右邊檢核結果，點標色片段會定位到右邊的說明") + """
<div class="meta"><span><b>預計時間</b> 3～4 小時</span><span><b>先完成</b> 後端第 12 章</span><span><b>對應 SPEC</b> 前端 4.3、4.4</span></div>"""

CH13 = [
    ("models", "型別與 CopyService", W13.add(f"{A}/core/api/models.ts", "typescript", "在最後加入") +
     W13.f(f"{A}/core/api/copy.service.ts", "typescript") + points(
        "<code>CopyDetail</code> 的欄位對照後端 SPEC 7.3 的回應範例。")),

    ("copy-text", "採用建議的文字處理", W13.f(f"{CP}/copy-text.ts", "typescript") + W13.f(f"{CP}/copy-text.spec.ts", "typescript") + points(
        "建議剛好寫成「改為「…」」才能直接替換，其他寫法是說明，只能複製（前端 SPEC 4.4）。",
        "替換時要把 fullText 的位置換回標題、賣點、描述三個欄位；跨欄位就放棄替換。")),

    ("finding-list", "檢核結果清單", W13.f(f"{CP}/finding-list/finding-list.component.ts", "typescript") +
     W13.f(f"{CP}/finding-list/finding-list.component.html", "xml") + W13.f(f"{CP}/finding-list/finding-list.component.scss", "scss") + points(
        "編輯器與審核頁（第 16 章）共用，<code>readonly</code> 時不顯示按鈕。",
        "每筆的 id 是 <code>finding-31</code> 這種格式，點標色片段時用它捲動到對應說明。")),

    ("new", "新增文案（生成／匯入）", shot("copy-import.png", "匯入現成文案") +
     W13.f(f"{CP}/copy-new/copy-new.component.ts", "typescript") + W13.f(f"{CP}/copy-new/copy-new.component.html", "xml") +
     W13.f(f"{CP}/copy-new/copy-new.component.scss", "scss") + points(
        "生成可能要 15 秒：顯示進度條與已等待秒數；取消就是 <code>unsubscribe()</code>。",
        "上傳 .txt 用瀏覽器內建的 <code>FileReader</code> 讀成文字。",
        "<code>@if … as</code> 只能寫在第一個 <code>@if</code>，不能寫在 <code>@else if</code>。")),

    ("editor", "文案編輯器", W13.f(f"{CP}/copy-editor/copy-editor.component.ts", "typescript") +
     W13.f(f"{CP}/copy-editor/copy-editor.component.html", "xml") + W13.f(f"{CP}/copy-editor/copy-editor.component.scss", "scss") + points(
        "標色一律用後端的 <code>currentVersion.fullText</code>，不要在前端自己組字串（CLAUDE.md 的規定）。",
        "採用建議 → 產生新內容 → 呼叫「新增版本」，後端會自動重新檢核。",
        "左右兩欄用 CSS Grid，900px 以下改成上下排列。")),

    ("list", "我的文案", W13.f(f"{CP}/copy-list/copy-list.component.ts", "typescript") +
     W13.f(f"{CP}/copy-list/copy-list.component.html", "xml") + W13.f(f"{CP}/copy-list/copy-list.component.scss", "scss") +
     W13.f(f"{A}/app.routes.ts", "typescript", "修改")),

    ("test", "測試", W13.f(f"{CP}/copy-editor/copy-editor.component.spec.ts", "typescript") + TEST + check("<p>全部通過。</p>")),

    ("run", "試試看", check("""<p>buyer 登入 → 商品 → 新增文案 → 匯入現成文案，描述寫「每天一杯控制血壓，增強免疫力」。匯入後：</p>
<ul class="plain">
<li>「控制血壓」紅底、「增強免疫力」橘底，點一下右邊會定位到說明。</li>
<li>按「增強免疫力」的「採用建議」→ 變成第 2 版，文字換成「營養補給」。</li>
<li>按「編輯」改掉「控制血壓」→ 儲存新版本後高風險變成 0。</li>
</ul>""") + trouble("生成時出現「AI 回應異常」或「尚未設定 LLM_BASE_URL」", "<p>後端 <code>.env</code> 的 LLM 設定沒填或不正確。沒有 LLM 時可以先用「匯入」練習。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/copy-editor
git add .
git commit -m "feat: 新增文案（生成與匯入）與文案編輯器"
git push -u origin feature/copy-editor""")),
]


# ───────────────────────── 第 14 章 版本紀錄 ─────────────────────────
W14 = Snap(WEB, "feat: 版本紀錄與並排比較")
CH14_GOAL = """<p class="lead">列出文案的所有版本與風險筆數，勾選兩個版本並排比較。</p>
""" + shot("versions.png", "版本紀錄（/copies/:id/versions）") + """
<div class="meta"><span><b>預計時間</b> 1 小時</span><span><b>對應 SPEC</b> 前端 4.5</span></div>"""

CH14 = [
    ("service", "型別與 service", W14.add(f"{A}/core/api/models.ts", "typescript", "在最後加入") +
     W14.add(f"{A}/core/api/copy.service.ts", "typescript", "加入"), ),
    ("component", "版本紀錄頁", W14.f(f"{CP}/copy-versions/copy-versions.component.ts", "typescript") +
     W14.f(f"{CP}/copy-versions/copy-versions.component.html", "xml") +
     W14.f(f"{CP}/copy-versions/copy-versions.component.scss", "scss") + points(
        "勾選的版本號存在 signal 陣列，<code>.slice(-2)</code> 保證最多兩個。",
        "<code>compared</code> 是 computed：勾選改變時並排內容自動更新。",
        "POC 只做並排，不做逐字差異。")),
    ("routes", "路由", W14.f(f"{A}/app.routes.ts", "typescript", "修改") + points("版本紀錄所有角色都能看，主管審核時也會參考。")),
    ("test", "測試", W14.f(f"{CP}/copy-versions/copy-versions.component.spec.ts", "typescript") + TEST + check("<p>全部通過。</p>")),
    ("commit", "提交到 Git", term("""git checkout -b feature/versions
git add .
git commit -m "feat: 版本紀錄與並排比較"
git push -u origin feature/versions""")),
]


# ───────────────────────── 第 16 章 送審、匯出與審核頁 ─────────────────────────
W16 = Snap(WEB, "feat: 送審、匯出、待審清單與審核頁")
RV = f"{A}/features/review"
CH16_GOAL = """<p class="lead">文案編輯器加上「送審」與「匯出」；主管有待審清單與審核頁，可以核准或退回（理由必填）。</p>
""" + shot("review-reject.png", "審核頁：退回時必須填寫理由") + """
<div class="meta"><span><b>預計時間</b> 2 小時</span><span><b>先完成</b> 後端第 15 章</span><span><b>對應 SPEC</b> 前端 4.4 底部操作列、4.6</span></div>"""

CH16 = [
    ("service", "API", W16.add(f"{A}/core/api/models.ts", "typescript", "在最後加入") +
     W16.add(f"{A}/core/api/copy.service.ts", "typescript", "加入") + points(
        "匯出要帶 token，不能直接用 <code>&lt;a href&gt;</code>，所以用 <code>responseType: 'blob'</code> 取得檔案內容。")),

    ("editor", "編輯器的送審與匯出", W16.f(f"{CP}/copy-editor/copy-editor.component.ts", "typescript", "修改") +
     W16.f(f"{CP}/copy-editor/copy-editor.component.html", "xml", "修改") + points(
        "送審按鈕只在 CHECKED 顯示；<code>submittable</code> 為 false 時 disabled，滑過提示「仍有高風險詞句」。",
        "disabled 的按鈕不會觸發 tooltip，所以 tooltip 放在外層 span。",
        "下載：用 Blob 建立暫時網址，模擬點擊 <code>&lt;a download&gt;</code>，再釋放網址。")),

    ("list", "待審清單", W16.f(f"{RV}/review-list/review-list.component.ts", "typescript") + W16.f(f"{RV}/review-list/review-list.component.html", "xml")),

    ("page", "審核頁", W16.f(f"{RV}/review-page/review-page.component.ts", "typescript") +
     W16.f(f"{RV}/review-page/review-page.component.html", "xml") + W16.f(f"{RV}/review-page/review-page.component.scss", "scss") + points(
        "重用第 10 章的標色元件與第 13 章的檢核結果清單（readonly）。",
        "退回用第 10 章的確認對話框，<code>requireReason: true</code>；按取消時對話框回傳 undefined，不送出。")),

    ("routes", "路由", W16.f(f"{A}/app.routes.ts", "typescript", "修改")),

    ("test", "測試", W16.f(f"{RV}/review-page/review-page.component.spec.ts", "typescript") +
     W16.f(f"{CP}/copy-editor/copy-editor.component.spec.ts", "typescript", "修改") + points(
        "<code>MatDialog</code> 用假的 spy 取代，<code>afterClosed()</code> 回傳想測的結果。") + TEST + check("<p>全部通過。</p>")),

    ("run", "走一次完整流程", check("""<ol class="plain">
<li>buyer：文案沒有 HIGH 時按「送審」。</li>
<li>reviewer 登入 → 待審核 → 點文案 → 退回，不填理由會顯示「必須填寫理由」。</li>
<li>buyer：文案頁頂端看到退回理由 → 編輯 → 儲存新版本 → 再送審。</li>
<li>reviewer 核准 → buyer 按「匯出」下載 csv。</li>
</ol>""")),

    ("commit", "提交到 Git", term("""git checkout -b feature/review-pages
git add .
git commit -m "feat: 送審、匯出、待審清單與審核頁"
git push -u origin feature/review-pages""")),
]


# ───────────────────────── 第 18 章 後台頁面 ─────────────────────────
W18 = Snap(WEB, "feat: 後台頁面（品類、法規規則與 CSV 匯入、文案模板）")
AD = f"{A}/features/admin"
CH18_GOAL = """<p class="lead">管理員的三個後台頁：品類（新增、編輯）、法規規則（篩選、搜尋、CSV 匯入）、文案模板（佔位符提示、範例文案）。</p>
""" + shot("admin-rules.png", "法規規則：CSV 匯入後顯示成功與失敗筆數") + """
<div class="meta"><span><b>預計時間</b> 2～3 小時</span><span><b>先完成</b> 後端第 17 章</span><span><b>對應 SPEC</b> 前端 4.7</span></div>"""

CH18 = [
    ("api", "型別與 service", W18.add(f"{A}/core/api/models.ts", "typescript", "在最後加入") +
     W18.f(f"{A}/core/api/category.service.ts", "typescript", "修改") + W18.f(f"{A}/core/api/rule.service.ts", "typescript") +
     W18.add(f"{A}/core/api/template.service.ts", "typescript", "加入") + points(
        "<code>Omit&lt;Rule, 'id' | 'categoryCode'&gt;</code>：從既有型別去掉幾個欄位，不用重寫一次。",
        "上傳檔案用 <code>FormData</code>，HttpClient 會自動用 multipart/form-data 送出。")),

    ("categories", "品類維護", W18.f(f"{AD}/category-form-dialog/category-form-dialog.component.ts", "typescript") +
     W18.f(f"{AD}/category-form-dialog/category-form-dialog.component.html", "xml") +
     W18.f(f"{AD}/category-list/category-list.component.ts", "typescript", "修改") +
     W18.f(f"{AD}/category-list/category-list.component.html", "xml", "修改") + points(
        "對話框用 <code>MAT_DIALOG_DATA</code> 接收要編輯的資料，關閉時回傳 true 代表有儲存，列表才重新載入。",
        "表單外的送出按鈕用 <code>form=\"category-form\"</code> 指定要送出哪個表單。")),

    ("rules", "法規規則與 CSV 匯入", W18.f(f"{AD}/rule-form-dialog/rule-form-dialog.component.ts", "typescript") +
     W18.f(f"{AD}/rule-form-dialog/rule-form-dialog.component.html", "xml") +
     W18.f(f"{AD}/rule-list/rule-list.component.ts", "typescript") + W18.f(f"{AD}/rule-list/rule-list.component.html", "xml") +
     W18.f(f"{AD}/rule-list/rule-list.component.scss", "scss") + points(
        "搜尋 pattern 在前端用 computed 篩選，規則數量不多不用打 API。",
        "file input 選完後把 <code>value</code> 清空，同一個檔案才能再選一次。")),

    ("templates", "文案模板", shot("admin-template.png", "編輯模板：顯示可用的佔位符") +
     W18.f(f"{AD}/template-form-dialog/template-form-dialog.component.ts", "typescript") +
     W18.f(f"{AD}/template-form-dialog/template-form-dialog.component.html", "xml") +
     W18.f(f"{AD}/template-list/template-list.component.ts", "typescript") + W18.f(f"{AD}/template-list/template-list.component.html", "xml")),

    ("routes", "路由與建置設定", W18.f(f"{A}/app.routes.ts", "typescript", "修改") + points(
        "頁面變多後首次載入的程式超過 500kB，<code>angular.json</code> 的 production budgets 把 initial 的警告上限調到 800kB。")),

    ("test", "測試", W18.f(f"{AD}/rule-list/rule-list.component.spec.ts", "typescript") +
     W18.f(f"{AD}/template-form-dialog/template-form-dialog.component.spec.ts", "typescript") +
     W18.f(f"{AD}/category-list/category-list.component.spec.ts", "typescript", "修改") + TEST + check("<p>全部通過。</p>")),

    ("run", "驗證「品類通用」", check("""<p>admin 登入 → 後台：品類 → 新增「COSMETIC 化粧品」→ 到商品表單，品類下拉立即出現化粧品，前端一行程式都沒改（前端 SPEC 第 8 節驗收）。</p>""")),

    ("commit", "提交到 Git", term("""git checkout -b feature/admin-pages
git add .
git commit -m "feat: 後台頁面（品類、法規規則與 CSV 匯入、文案模板）"
git push -u origin feature/admin-pages""")),
]
