"""課程路線（前後端交錯）。file 有值的章節代表已完成、可以點進去。"""

PHASES = [
    ("打地基", "建立前後端專案，讓資料從 MySQL 一路顯示到畫面", [
        dict(no=0, side="shared", title="環境準備", desc="安裝 JDK、MySQL、Node.js、Angular CLI、Eclipse 與 VS Code", file="ch00-setup.html", key="cc-tut-ch00"),
        dict(no=1, side="back", title="專案建立與品類 API", desc="Spring Boot 專案、Flyway 建表、GET /categories、三層測試", file="ch01-backend-category-api.html", key="cc-tut-ch01"),
        dict(no=2, side="front", title="專案建立與品類列表頁", desc="Angular 專案、proxy、CategoryService、Material 表格", file="ch02-frontend-category-list.html", key="cc-tut-ch02"),
    ]),
    ("登入與權限", "三種角色登入後看到不同選單，API 依角色擋權限", [
        dict(no=3, side="back", title="統一錯誤格式與輸入驗證", desc="GlobalExceptionHandler、Bean Validation、SPEC 的錯誤碼", file="ch03-backend-errors.html", key="cc-tut-ch03"),
        dict(no=4, side="back", title="登入、JWT 與角色權限", desc="Spring Security、BCrypt、/auth/login 與 /auth/me", file="ch04-backend-auth.html", key="cc-tut-ch04"),
        dict(no=5, side="front", title="登入頁、Token 與攔截器", desc="登入表單、sessionStorage、JWT 與錯誤攔截器", file="ch05-frontend-login.html", key="cc-tut-ch05"),
        dict(no=6, side="front", title="路由守衛與角色選單", desc="functional guard、依角色顯示選單與首頁導向", file="ch06-frontend-guards.html", key="cc-tut-ch06"),
    ]),
    ("商品資料", "採購人員用表單建立商品，不需要寫提示詞", [
        dict(no=7, side="back", title="商品 CRUD 與分頁", desc="products 資料表、JSON 欄位、分頁查詢", file="ch07-backend-products.html", key="cc-tut-ch07"),
        dict(no=8, side="front", title="商品表單", desc="Reactive Forms、動態賣點列表、後端驗證錯誤對應欄位", file="ch08-frontend-product-form.html", key="cc-tut-ch08"),
    ]),
    ("法規檢核", "系統的核心：找出違規詞句並標出正確位置", [
        dict(no=9, side="back", title="規則庫與檢核引擎", desc="KEYWORD／REGEX 比對、白名單、正規化與位置換算", file="ch09-backend-compliance-engine.html", key="cc-tut-ch09"),
        dict(no=10, side="front", title="風險標色元件", desc="cc-highlighted-text、UTF-16 位置切割、emoji 測試", file="ch10-frontend-highlighted-text.html", key="cc-tut-ch10"),
    ]),
    ("文案生成與編輯", "用 AI 生成文案、檢核、採用改寫建議並保留每個版本", [
        dict(no=11, side="back", title="LlmClient、文案生成與匯入", desc="OpenAI 相容 API、JSON 驗證與重試、模板佔位符", file="ch11-backend-llm.html", key="cc-tut-ch11"),
        dict(no=12, side="back", title="文案版本與狀態機", desc="copy_versions 不覆寫、CopyStatus 狀態轉換", file="ch12-backend-copies.html", key="cc-tut-ch12"),
        dict(no=13, side="front", title="新增文案與文案編輯器", desc="生成／匯入流程、標色檢視、一鍵採用建議", file="ch13-frontend-copy-editor.html", key="cc-tut-ch13"),
        dict(no=14, side="front", title="版本紀錄", desc="版本列表與兩版並排比較", file="ch14-frontend-versions.html", key="cc-tut-ch14"),
    ]),
    ("審核流程", "送審、主管核准或退回、匯出定稿", [
        dict(no=15, side="back", title="送審、審核與匯出", desc="HIGH 不可送審、退回必填理由、txt／csv 匯出", file="ch15-backend-review.html", key="cc-tut-ch15"),
        dict(no=16, side="front", title="送審、匯出與審核頁", desc="送審與匯出按鈕、待審清單、退回理由對話框", file="ch16-frontend-review.html", key="cc-tut-ch16"),
    ]),
    ("後台與驗收", "不改程式就能新增品類，並用測試集驗證抓取率", [
        dict(no=17, side="back", title="後台維護與規則 CSV 匯入", desc="品類、規則、模板的新增與編輯", file="ch17-backend-admin.html", key="cc-tut-ch17"),
        dict(no=18, side="front", title="後台頁面", desc="品類、規則、模板維護頁與 CSV 上傳", file="ch18-frontend-admin.html", key="cc-tut-ch18"),
        dict(no=19, side="shared", title="驗收測試集與 Demo", desc="30 篇測試集、抓取率與誤報率、Demo 流程", file="ch19-acceptance.html", key="cc-tut-ch19"),
    ]),
    ("延伸功能", "圖文 prompt 與商品圖檢核", [
        dict(no=20, side="shared", title="延伸：圖文 prompt", desc="品類圖片風格規範、LLM 畫面描述＋原封不動的核准文字", file="ch20-image-prompt.html", key="cc-tut-ch20"),
        dict(no=21, side="shared", title="延伸：商品圖檢核", desc="vision LLM 讀圖上文字、品類圖片檢核規範、圖片有 HIGH 不能送審", file="ch21-image-check.html", key="cc-tut-ch21"),
    ]),
]

CHAPTERS = [c for _, _, chs in PHASES for c in chs]


def neighbors(no):
    i = next(i for i, c in enumerate(CHAPTERS) if c["no"] == no)
    prev_ch = CHAPTERS[i - 1] if i > 0 else None
    next_ch = CHAPTERS[i + 1] if i + 1 < len(CHAPTERS) else None
    return CHAPTERS[i], prev_ch, next_ch
