"""後端第 3、4、7、9、11、12、15、17、19 章。程式碼都取自該章完成時的 commit。"""
from common import code, term, trouble
from gitsrc import API, J, T, Snap, check, warn, strip_method
from tutsite import points

M = "src/main/resources/db/migration"


def run_test(extra=""):
    return term("./gradlew test" + extra)


# ───────────────────────── 第 3 章 統一錯誤格式與輸入驗證 ─────────────────────────
S3 = Snap(API, "feat: 統一錯誤格式與例外處理")
E = f"{J}/common/exception"


def _no_security(src):
    # 第 3 章還沒加入 Spring Security，先拿掉「權限不足」的處理；第 4 章再補上
    return strip_method(src, "handleAccessDenied", "import org.springframework.security.access.AccessDeniedException;")


CH3_GOAL = """<p class="lead">讓所有 API 出錯時都回傳同一種格式，前端只要看 <code>code</code> 就知道發生什麼事：</p>
""" + code('{ "code": "NOT_FOUND", "message": "找不到這個網址", "details": {} }', "json", tag="錯誤回應") + """
<p>做法是「Service 丟例外，<code>GlobalExceptionHandler</code> 統一轉成 JSON」。Controller 和 Service 都不用自己組錯誤回應。</p>
<div class="meta"><span><b>預計時間</b> 1 小時</span><span><b>對應 SPEC</b> 7.1 錯誤格式</span></div>"""

CH3 = [
    ("codes", "定義錯誤代碼", """
<p>SPEC 7.1 列出所有錯誤代碼與 HTTP 狀態，照抄成 enum：</p>
""" + S3.f(f"{E}/ErrorCode.java", "java") + S3.f(f"{E}/ErrorResponse.java", "java") + points(
        "code 名稱前端會拿來判斷，不能隨便改。",
        "<code>INTERNAL_ERROR</code> 是程式 bug 時用的，SPEC 歸在「其他」。")),

    ("exceptions", "建立例外類別", """
<p>先寫一個父類別 <code>ApiException</code>，每種錯誤一個子類別。之後 Service 只要 <code>throw new NotFoundException("…")</code>：</p>
""" + S3.f(f"{E}/ApiException.java", "java") + S3.f(f"{E}/NotFoundException.java", "java") + """
<p>其他子類別寫法相同，只差錯誤代碼：<code>InvalidStateException</code>（409）、<code>HighRiskExistsException</code>（422）、<code>LlmBadResponseException</code>（502）、<code>LlmRateLimitedException</code>（503）、<code>UnauthorizedException</code>（401）。</p>
""" + S3.f(f"{E}/ValidationException.java", "java") + points(
        "繼承 <code>RuntimeException</code>，方法上不用寫 <code>throws</code>。",
        "<code>ValidationException</code> 處理 Bean Validation 做不到的檢查，例如「退回時必須填寫理由」。")),

    ("handler", "GlobalExceptionHandler", S3.f(f"{E}/GlobalExceptionHandler.java", "java", transform=_no_security) + points(
        "<code>@RestControllerAdvice</code>：所有 Controller 丟出的例外都會經過這裡。",
        "<code>@Valid</code> 驗證失敗會丟 <code>MethodArgumentNotValidException</code>，這裡把每個欄位的錯誤放進 <code>details</code>，前端就能顯示在對應欄位。",
        "沒預料到的錯誤只記 log，不把例外細節回給前端，避免洩漏系統資訊。")),

    ("run", "試試看", term("""./gradlew bootRun
curl -i http://localhost:8080/api/v1/not-exist""") + check("""<p>回應狀態 <code>404</code>，內容是 <code>{"code":"NOT_FOUND","message":"找不到這個網址","details":{}}</code>。</p>
<p>欄位驗證的效果下一章（登入 API）就看得到。</p>""")),

    ("commit", "提交到 Git", term("""git checkout -b feature/error-handling
git add .
git commit -m "feat: 統一錯誤格式與例外處理"
git push -u origin feature/error-handling""")),
]


# ───────────────────────── 第 4 章 登入、JWT 與角色權限 ─────────────────────────
S4 = Snap(API, "feat: 登入、JWT 與角色權限")
CH4_GOAL = """<p class="lead">加入 Spring Security：用 email 與密碼登入取得 JWT，之後每個請求帶著 token，後端依角色決定能不能執行。</p>
<div class="flow">
  <div class="node"><b>POST /auth/login</b><span>驗證帳密</span></div><div class="arrow">→</div>
  <div class="node"><b>回傳 token</b><span>內含 id 與角色</span></div><div class="arrow">→</div>
  <div class="node"><b>Authorization: Bearer …</b><span>之後每個請求</span></div><div class="arrow">→</div>
  <div class="node"><b>@PreAuthorize</b><span>檢查角色</span></div>
</div>
<div class="meta"><span><b>預計時間</b> 2～3 小時</span><span><b>對應 SPEC</b> 第 2 節角色、7.2 端點</span></div>"""

CH4 = [
    ("deps", "加入套件與設定", S4.add("build.gradle", "groovy", "在 dependencies 加入") +
     S4.add("src/main/resources/application.yml", "yaml", "在最後加入") +
     S4.add(".env.example", "ini", "修改") + points(
        "JWT 用 Spring 內建的 OAuth2 Resource Server 驗證，不需要自己寫過濾器。",
        "<code>.env</code> 也要加上 <code>JWT_SECRET</code>，至少 32 個字元。",
        "springdoc 3.x 才支援 Spring Boot 4，裝好後有 Swagger UI 可以測 API。")),

    ("users", "使用者資料表與種子帳號", S4.f(f"{M}/V3__create_users.sql", "sql") + S4.f(f"{M}/V4__seed_users.sql", "sql") + points(
        "密碼只存 BCrypt 雜湊。種子資料的雜湊是用 <code>new BCryptPasswordEncoder().encode(\"buyer123\")</code> 產生的。",
        "三個預設帳號：buyer、reviewer、admin（密碼寫在 <code>.env.example</code> 註解）。")),

    ("entity", "User 與 Role", S4.f(f"{J}/user/entity/Role.java", "java") + S4.f(f"{J}/user/entity/User.java", "java") +
     S4.f(f"{J}/user/repository/UserRepository.java", "java") + S4.f(f"{J}/user/dto/UserResponse.java", "java") + points(
        "角色是系統權限的一部分（不是業務資料），所以用 enum；品類才是資料。",
        "<code>@Enumerated(EnumType.STRING)</code> 讓資料庫存 <code>BUYER</code> 而不是 0、1、2。",
        "<code>UserResponse</code> 不含密碼雜湊。")),

    ("security", "SecurityConfig", S4.f(f"{J}/auth/config/JwtProperties.java", "java") + S4.f(f"{J}/auth/config/SecurityConfig.java", "java") + points(
        "除了登入與 API 文件，其他 API 都要登入（<code>anyRequest().authenticated()</code>）。",
        "token 裡的 <code>role</code> 轉成 <code>ROLE_BUYER</code> 這種權限，<code>@PreAuthorize(\"hasRole('BUYER')\")</code> 才認得。",
        "401、403 也用統一錯誤格式回傳。") +
     warn("<p>網路上很多教學要你寫 <code>JwtFilter extends OncePerRequestFilter</code>，那是舊做法。這裡用內建的 <code>oauth2ResourceServer().jwt()</code>，程式少很多。</p>")),

    ("current-user", "取得目前登入的使用者", S4.f(f"{J}/auth/config/CurrentUser.java", "java") + points(
        "Controller 方法參數寫 <code>@AuthenticationPrincipal Jwt jwt</code>，再用 <code>CurrentUser.from(jwt)</code> 取得 id 與角色。")),

    ("login", "登入 API", S4.f(f"{J}/auth/dto/LoginRequest.java", "java") + S4.f(f"{J}/auth/dto/LoginResponse.java", "java") +
     S4.f(f"{J}/auth/service/AuthService.java", "java") + S4.f(f"{J}/auth/controller/AuthController.java", "java") + points(
        "帳號不存在和密碼錯誤回同一個訊息「帳號或密碼錯誤」，不讓人猜出哪些 email 有註冊。",
        "token 只放 id 與角色，不放個資。",
        "<code>@Valid</code> 搭配上一章的 GlobalExceptionHandler，欄位錯誤會自動回 400。")),

    ("handler", "補上「權限不足」的錯誤處理", """
<p>第 3 章先拿掉的 <code>AccessDeniedException</code> 處理，現在有 Spring Security 了，加回 <code>GlobalExceptionHandler</code>：</p>
""" + code('''import org.springframework.security.access.AccessDeniedException;

    /** @PreAuthorize 角色不符 */
    @ExceptionHandler(AccessDeniedException.class)
    public ResponseEntity<ErrorResponse> handleAccessDenied(AccessDeniedException ex) {
        ErrorCode code = ErrorCode.FORBIDDEN;
        return ResponseEntity.status(code.getStatus()).body(ErrorResponse.of(code, "沒有權限執行這個操作"));
    }''', "java", path=f"{E}/GlobalExceptionHandler.java（加入）") + S4.f(f"{J}/common/config/OpenApiConfig.java", "java")),

    ("test", "撰寫測試", S4.add("src/test/resources/application.yml", "yaml", "在最後加入") +
     S4.f(f"{T}/support/TestUsers.java", "java") +
     S4.f(f"{T}/auth/AuthIntegrationTest.java", "java") +
     S4.f(f"{T}/category/CategoryControllerTest.java", "java", "修改") + points(
        "<code>TestUsers.buyer()</code> 是「假登入」，測試不用真的呼叫登入 API。",
        "<code>@SpringBootTest</code> 啟動整個程式，測試真的走一遍登入 → 帶 token → 呼叫 API。",
        "品類的 Controller 測試加上 <code>@Import(SecurityConfig.class)</code>，並多測「沒帶 token 回 401」。") +
     run_test() + check("<p>全部通過。</p>")),

    ("swagger", "用 Swagger UI 試試看", term("./gradlew bootRun") + """
<ol class="plain">
<li>打開 <a href="http://localhost:8080/swagger-ui.html" target="_blank" rel="noopener">http://localhost:8080/swagger-ui.html</a>。</li>
<li>找到 <code>POST /api/v1/auth/login</code> → Try it out，輸入 <code>{"email":"buyer@example.com","password":"buyer123"}</code>，複製回應裡的 token。</li>
<li>按右上角 Authorize，貼上 token，再試 <code>GET /api/v1/auth/me</code>。</li>
</ol>""" + check("<p>沒有 Authorize 時呼叫 <code>/categories</code> 得到 401；Authorize 之後得到品類資料。</p>") +
     trouble("JWT_SECRET 必須設定，且至少 32 個字元", "<p><code>.env</code> 裡的 <code>JWT_SECRET</code> 沒設或太短。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/auth
git add .
git commit -m "feat: 登入、JWT 與角色權限"
git push -u origin feature/auth""")),
]


# ───────────────────────── 第 7 章 商品 CRUD 與分頁 ─────────────────────────
S7 = Snap(API, "feat: 商品 CRUD 與分頁")
P7 = f"{J}/product"
CH7_GOAL = """<p class="lead">採購人員用表單建立商品，後端提供新增、查詢、修改與分頁列表。賣點存在 MySQL 的 <code>JSON</code> 欄位。</p>
<div class="meta"><span><b>預計時間</b> 2 小時</span><span><b>對應 SPEC</b> 第 4 節 products、7.2 /products</span></div>"""

CH7 = [
    ("table", "products 資料表", S7.f(f"{M}/V5__create_products.sql", "sql") + points(
        "<code>selling_points JSON</code>：一個欄位存整個陣列，不用另外開一張賣點表。",
        "<code>FOREIGN KEY</code> 確保商品的品類、建立者一定存在。")),

    ("entity", "Product Entity", S7.f(f"{P7}/entity/Product.java", "java") + points(
        "<code>@ManyToOne(fetch = LAZY)</code>：多個商品屬於一個品類，用到時才查。",
        "<code>@JdbcTypeCode(SqlTypes.JSON)</code> 讓 <code>List&lt;String&gt;</code> 自動轉成 JSON。",
        "所有可修改欄位集中在 <code>update(...)</code> 一個方法，比一堆 setter 清楚。")),

    ("repo", "Repository 與分頁", S7.f(f"{P7}/repository/ProductRepository.java", "java") + S7.f(f"{J}/common/dto/PageResponse.java", "java") + points(
        "<code>@EntityGraph</code> 把品類與建立者一起查出來，避免列表每一列各查一次（N+1 問題）。",
        "不直接回傳 Spring 的 <code>Page</code>，自己定義 <code>PageResponse</code>，JSON 格式才穩定。")),

    ("dto", "DTO 與驗證", S7.f(f"{P7}/dto/ProductRequest.java", "java") + S7.f(f"{P7}/dto/ProductResponse.java", "java") + points(
        "驗證規則和前端表單一致：品名必填 100 字內、賣點 1～5 點、每點 50 字內。",
        "<code>List&lt;@NotBlank String&gt;</code> 可以驗證清單裡的每一個元素。")),

    ("service", "Service 與 Controller", S7.f(f"{P7}/service/ProductService.java", "java") + S7.f(f"{P7}/controller/ProductController.java", "java") + points(
        "品類不存在或停用時丟 <code>ValidationException(\"categoryId\", …)</code>，前端可以顯示在品類欄位。",
        "ADMIN 可以做所有操作，所以角色條件都寫成 <code>hasAnyRole('BUYER', 'ADMIN')</code>。",
        "新增成功回 <code>201 Created</code>（<code>@ResponseStatus</code>）。")),

    ("test", "整合測試", S7.f(f"{T}/product/ProductApiTest.java", "java") + points(
        "<code>@Transactional</code> 加在測試類別上：每個測試結束後資料會復原。",
        "除了成功的情況，也測驗證錯誤、品類不存在、角色不符、找不到資料。") + run_test(" --tests '*ProductApiTest'") + check("<p>5 個測試通過。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/products
git add .
git commit -m "feat: 商品 CRUD 與分頁"
git push -u origin feature/products""")),
]


# ───────────────────────── 第 9 章 規則庫與檢核引擎 ─────────────────────────
S9 = Snap(API, "feat: 法規規則庫與檢核引擎")
C9 = f"{J}/compliance"
# V7 已經套用過，不能改檔（Flyway checksum 會不符）；教材顯示前端改版後的說法
_V7_HEAD = [l.replace("其他寫法前端提供「複製建議」。", "其他寫法前端提供「修改這裡」，並把「」裡的例句做成可點選的替換按鈕。")
            for l in S9.text(f"{M}/V7__seed_food_rules.sql").splitlines()[:9]]
CH9_GOAL = """<p class="lead">系統的核心：用資料庫裡的規則比對文案，找出違規詞句，並回報它在「使用者看到的原文」中的正確位置。</p>
<div class="flow">
  <div class="node"><b>正規化</b><span>全形轉半形、合併空白</span></div><div class="arrow">→</div>
  <div class="node"><b>規則比對</b><span>KEYWORD／REGEX</span></div><div class="arrow">→</div>
  <div class="node"><b>合併重疊</b><span>保留風險較高的</span></div><div class="arrow">→</div>
  <div class="node"><b>白名單排除</b><span>ALLOW 覆蓋的移除</span></div>
</div>
<div class="meta"><span><b>預計時間</b> 3 小時</span><span><b>對應 SPEC</b> 第 5 節檢核引擎</span></div>"""

CH9 = [
    ("table", "規則資料表與種子規則", S9.f(f"{M}/V6__create_compliance_rules.sql", "sql") + """
<p>種子規則依認定準則第 4、5 條整理（節錄前幾條與白名單）：</p>
""" + code("\n".join(_V7_HEAD +["-- ……（完整內容見 repo）"] +
                     [l for l in S9.text(f"{M}/V7__seed_food_rules.sql").splitlines() if "FD-ALW-001" in l]),
                     "sql", path=f"{M}/V7__seed_food_rules.sql（節錄）") + points(
        "規則是資料：新增規則不用改 Java 程式。",
        "<code>ALLOW</code> 是白名單（認定準則附件的可用詞句），命中時抵銷其他規則。",
        "pattern 不要用反斜線，MySQL 字串會把它當跳脫字元；用 <code>[.]</code> 代替 <code>\\.</code>。")),

    ("enums", "Entity 與列舉", S9.f(f"{C9}/entity/RiskLevel.java", "java") + S9.f(f"{C9}/entity/MatchType.java", "java") +
     S9.f(f"{C9}/entity/Detector.java", "java") + S9.f(f"{C9}/entity/ComplianceRule.java", "java") +
     S9.f(f"{C9}/repository/ComplianceRuleRepository.java", "java") + points(
        "<code>RiskLevel</code> 有 priority，合併重疊時比較誰比較嚴重。")),

    ("normalize", "正規化與位置對照表", """
<p>使用者可能寫「１００％」或在詞中間多打空白。比對前先正規化，但<strong>位置必須換回原文</strong>，前端標色才不會錯位。</p>
""" + S9.f(f"{C9}/engine/NormalizedText.java", "java") + S9.f(f"{C9}/engine/TextNormalizer.java", "java") + points(
        "位置一律是 Java <code>String</code> 的 index（UTF-16），和前端 JavaScript 相同。emoji 佔 2 個位置。",
        "<code>toOriginal[i]</code> 記錄正規化後第 i 個字在原文的位置。",
        "換行不合併，因為它分隔標題、賣點與描述。")),

    ("engine", "檢核引擎", S9.f(f"{C9}/engine/Detection.java", "java") + S9.f(f"{C9}/engine/ComplianceEngine.java", "java") + points(
        "引擎不連資料庫、不呼叫 LLM，規則與語意判斷結果都由呼叫端傳入，所以能用單元測試完整驗證。",
        "KEYWORD 用 <code>Pattern.quote</code> 照字面比對，<code>No.1</code> 的點不會被當成任意字元。",
        "合併的做法：依「風險高 → 規則層優先 → 範圍長」排序，一筆一筆放入，和已放入的重疊就丟掉。")),

    ("test", "單元測試", S9.f(f"{T}/compliance/TextNormalizerTest.java", "java") + S9.f(f"{T}/compliance/ComplianceEngineTest.java", "java") + points(
        "CLAUDE.md 要求的情境都要有：規則命中、白名單排除、位置換算（全形字與 emoji）、多條規則重疊。",
        "測試裡自己建立規則，不需要資料庫，跑起來很快。") + run_test(" --tests '*Compliance*' --tests '*TextNormalizer*'") + check("<p>13 個測試通過。</p>") +
     warn("<p>測試失敗時不要放寬檢核邏輯或刪測試（CLAUDE.md 的規定），先找出程式和預期哪裡不同。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/compliance-engine
git add .
git commit -m "feat: 法規規則庫與檢核引擎"
git push -u origin feature/compliance-engine""")),
]


# ───────────────────────── 第 11 章 LlmClient、模板與文案生成 ─────────────────────────
S11 = Snap(API, "feat: LlmClient 與文案模板")
# LLM client 在第 11 章之後修正了 402 的處理，教材直接用修正後的版本
S11b = Snap(API, "fix: LLM 額度不足（402）改回傳 LLM_RATE_LIMITED")
S11c = Snap(API, "chore: LLM 設定範例改為 Groq")
CH11_GOAL = """<p class="lead">接上免費 LLM：所有模型呼叫都經過 <code>LlmClient</code> 介面，輸出一律是 JSON 並驗證；再加上文案模板，使用者不用寫提示詞就能生成文案。</p>
<div class="flow">
  <div class="node"><b>商品資料＋模板</b><span>TemplateRenderer</span></div><div class="arrow">→</div>
  <div class="node"><b>CopyGenerator</b><span>組提示詞</span></div><div class="arrow">→</div>
  <div class="node"><b>LlmJsonCaller</b><span>解析＋驗證＋重試</span></div><div class="arrow">→</div>
  <div class="node"><b>LlmClient</b><span>OpenAI 相容 API</span></div>
</div>
<div class="meta"><span><b>預計時間</b> 2～3 小時</span><span><b>對應 SPEC</b> 5.3 LLM 呼叫約定</span></div>"""

CH11 = [
    ("config", "設定與套件", S11.add("build.gradle", "groovy", "在 dependencies 加入") +
     S11c.f("src/main/resources/application.yml", "yaml", "修改後全文") + S11c.f(".env.example", "ini") + points(
        "Spring Boot 4 把 <code>RestClient</code> 拆到 <code>spring-boot-starter-restclient</code>，要另外加。",
        "本專案使用 Groq 的免費方案：到 console.groq.com 申請 API key，<code>LLM_BASE_URL=https://api.groq.com/openai/v1</code>、<code>LLM_MODEL=openai/gpt-oss-120b</code>（可用模型依帳號而定，用 <code>/models</code> 查詢）；換服務只改這三個變數。",
        "沒有 LLM 時把 <code>SEMANTIC_CHECK_ENABLED</code> 設成 false，檢核仍可用規則層運作。")),

    ("client", "LlmClient 介面與實作", S11.f(f"{J}/llm/LlmClient.java", "java") + S11.f(f"{J}/llm/LlmOptions.java", "java") +
     S11.f(f"{J}/llm/LlmProperties.java", "java") + S11.f(f"{J}/llm/LlmConfig.java", "java") +
     S11b.f(f"{J}/llm/OpenAiCompatibleLlmClient.java", "java") + points(
        "Service 只依賴介面，測試時用 Mockito 換成假的，不會呼叫真實 LLM。",
        "HTTP 429（速率限制，免費方案連續生成時很常遇到）與 402（額度不足）轉成 <code>LlmRateLimitedException</code>，前端提示稍後再試。",
        "逾時 30 秒寫在 <code>LlmConfig</code>；把 RestClient 的建立放在設定類別，測試才能換成假伺服器。")),

    ("json", "JSON 解析、驗證與重試", S11.f(f"{J}/llm/LlmJsonCaller.java", "java") + S11.f(f"{J}/copy/dto/GeneratedCopy.java", "java") + points(
        "模型常把 JSON 包在 <code>```json</code> 裡，先取出第一個 { 到最後一個 }。",
        "解析失敗或驗證不通過重試 1 次，仍失敗丟 502，未驗證的內容不會存進資料庫。",
        "JSON 用 Jackson 3：套件是 <code>tools.jackson</code>。")),

    ("template", "文案模板", S11.f(f"{M}/V8__create_copy_templates.sql", "sql") + S11.f(f"{J}/template/entity/CopyTemplate.java", "java") +
     S11.f(f"{J}/template/repository/CopyTemplateRepository.java", "java") +
     S11.f(f"{J}/template/dto/TemplateRequest.java", "java") + S11.f(f"{J}/template/dto/TemplateResponse.java", "java") +
     S11.f(f"{J}/template/service/TemplateService.java", "java") + S11.f(f"{J}/template/controller/TemplateController.java", "java") + points(
        "種子模板在 <code>V9__seed_food_template.sql</code>（內容見 repo）。JSON 陣列用 <code>JSON_ARRAY(...)</code> 建立，MySQL 與測試用的 H2 都支援。",
        "查詢模板開放給所有登入者：生成文案要選模板，商品表單的通路選項也來自模板。新增、修改只有 ADMIN。",
        "每次修改模板版本號 +1。")),

    ("generate", "組提示詞與生成", S11.f(f"{J}/template/service/TemplateRenderer.java", "java") + S11.f(f"{J}/copy/service/CopyGenerator.java", "java") + points(
        "品牌規範、法規摘要、範例文案都來自資料庫，程式沒有寫死任何品類內容。",
        "分成 <code>buildPrompt</code>（要讀資料庫）與 <code>generate</code>（呼叫 LLM）兩步，下一章會用到。",
        "送給 LLM 的只有商品與文案內容，不送使用者個資。")),

    ("test", "測試（一律 mock LLM）", S11.add("src/test/resources/application.yml", "yaml", "在 app 底下加入") +
     S11.f(f"{T}/llm/LlmJsonCallerTest.java", "java") + S11b.f(f"{T}/llm/OpenAiCompatibleLlmClientTest.java", "java") +
     S11.f(f"{T}/copy/TemplateRendererTest.java", "java") + points(
        "<code>MockRestServiceServer</code> 假裝是 LLM 服務，檢查請求格式與 429 處理。",
        "單元測試絕對不能呼叫真實 LLM（CLAUDE.md 的規定）。") + run_test() + check("<p>全部通過。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/llm
git add .
git commit -m "feat: LlmClient 與文案模板"
git push -u origin feature/llm""")),
]


# ───────────────────────── 第 12 章 文案版本與狀態機 ─────────────────────────
S12 = Snap(API, "feat: 文案版本、狀態機與檢核流程")
CP = f"{J}/copy"
CH12_GOAL = """<p class="lead">把前面做好的零件串起來：生成或匯入文案、每次修改新增版本（不覆寫）、自動檢核、用狀態機控制能做哪些動作。</p>
""" + code("""DRAFT ──檢核──► CHECKED ──送審──► SUBMITTED ──核准──► APPROVED
  ▲               │                  │
  └──新增版本─────┘                  └──退回──► REJECTED ──新增版本──► DRAFT""", "plaintext", tag="SPEC 第 6 節狀態機") + """
<div class="meta"><span><b>預計時間</b> 3～4 小時</span><span><b>對應 SPEC</b> 第 4、6 節、7.3</span></div>"""

CH12 = [
    ("tables", "資料表", S12.f(f"{M}/V10__create_copies.sql", "sql") + points(
        "<code>copy_versions</code> 的 <code>(copy_id, version_no)</code> 唯一：同一份文案不會有兩個第 2 版。",
        "<code>review_logs</code> 先建好，第 15 章才寫入；文案詳情會一起回傳。")),

    ("status", "狀態機 CopyStatus", S12.f(f"{CP}/entity/CopyStatus.java", "java") + S12.f(f"{T}/copy/CopyStatusTest.java", "java") + points(
        "所有轉換規則集中在這個 enum，其他地方不能直接改狀態（CLAUDE.md 的規定）。",
        "不合法的轉換丟 <code>InvalidStateException</code>，回 409。")),

    ("entities", "Copy 與 CopyVersion", S12.f(f"{CP}/entity/CopySource.java", "java") + S12.f(f"{CP}/entity/Copy.java", "java") +
     S12.f(f"{CP}/entity/CopyVersion.java", "java") + S12.f(f"{CP}/service/FullTextBuilder.java", "java") + points(
        "<code>Copy</code> 沒有 <code>setStatus</code>，只有 <code>markChecked()</code>、<code>submit()</code> 這類動作方法。",
        "<code>CopyVersion</code> 沒有任何修改方法：建立後內容不再改變。",
        "檢核全文的組法固定，前端標色直接用後端給的 <code>fullText</code>。")),

    ("findings", "檢核結果與語意判斷層", S12.f(f"{J}/compliance/entity/ComplianceFinding.java", "java") +
     S12.f(f"{J}/compliance/repository/ComplianceFindingRepository.java", "java") +
     S12.f(f"{J}/compliance/service/SemanticChecker.java", "java") + S12.f(f"{J}/compliance/service/ComplianceChecker.java", "java") + points(
        "LLM 只回傳 <code>quote</code>（原文片段），位置由後端在原文中搜尋；找不到就丟棄，避免 LLM 亂給位置。",
        "<code>countByVersionIds</code> 一次算出多個版本的風險筆數，列表頁不用每列查一次。")),

    ("review-entity", "審核紀錄 Entity", S12.f(f"{J}/review/entity/ReviewAction.java", "java") + S12.f(f"{J}/review/entity/ReviewLog.java", "java") +
     S12.f(f"{J}/review/repository/ReviewLogRepository.java", "java") + S12.f(f"{J}/common/exception/ForbiddenException.java", "java")),

    ("repos-dto", "Repository 與 DTO", S12.f(f"{CP}/repository/CopyRepository.java", "java") + S12.f(f"{CP}/repository/CopyVersionRepository.java", "java") +
     S12.f(f"{CP}/dto/CopyContentRequest.java", "java") + S12.f(f"{CP}/dto/ImportCopyRequest.java", "java") +
     S12.f(f"{CP}/dto/GenerateCopyRequest.java", "java") + S12.f(f"{CP}/dto/RiskSummary.java", "java") +
     S12.f(f"{CP}/dto/FindingResponse.java", "java") + S12.f(f"{CP}/dto/CheckResult.java", "java") +
     S12.f(f"{CP}/dto/VersionContent.java", "java") + S12.f(f"{CP}/dto/ReviewLogResponse.java", "java") +
     S12.f(f"{CP}/dto/CopyDetailResponse.java", "java") + S12.f(f"{CP}/dto/CopySummaryResponse.java", "java") +
     S12.f(f"{CP}/dto/VersionSummaryResponse.java", "java") + points(
        "<code>CopyDetailResponse</code> 的欄位照 SPEC 7.3 的回應範例。",
        "<code>check</code> 在 DRAFT 時為 null，代表最新版本還沒檢核完成。")),

    ("service", "CopyService：分段交易", S12.f(f"{CP}/service/CopyService.java", "java") + points(
        "呼叫 LLM 可能要十幾秒，不能一直佔著資料庫連線，所以用 <code>TransactionTemplate</code> 分成「讀資料 → 呼叫 LLM → 寫結果」三段。",
        "檢核失敗（例如 LLM 回應錯誤）時，新版本已經存好、狀態停在 DRAFT，使用者可以按「重新檢核」。",
        "採購人員只能操作自己的文案，管理員可以操作全部。")),

    ("query", "查詢與 Controller", S12.f(f"{CP}/service/CopyQueryService.java", "java") + S12.f(f"{CP}/controller/CopyController.java", "java") + points(
        "採購人員的列表只看到自己的文案；主管與管理員看到全部。",
        "<code>submittable</code> = 狀態 CHECKED 且沒有 HIGH。")),

    ("test", "整合測試", S12.f(f"{T}/support/CopyTestHelper.java", "java") + S12.f(f"{T}/copy/CopyApiTest.java", "java") + points(
        "用 <code>@MockitoBean</code> 換掉 <code>LlmClient</code>，依系統提示詞回傳不同的假結果。",
        "驗證位置：「降血壓」在 fullText 的 25～28（標題與三點賣點加上換行共 25 個字）。",
        "<code>ProductApiTest</code> 原本檢查商品總數為 1，現在其他測試也會建立商品，所以拿掉那一行。") +
     run_test() + check("<p>全部通過。</p>")),

    ("run", "實際跑一次", term("""./gradlew bootRun
# 另一個終端機：登入取得 token 後匯入一篇文案
curl -s localhost:8080/api/v1/auth/login -H 'Content-Type: application/json' \\
  -d '{"email":"buyer@example.com","password":"buyer123"}'""") + """
<p>用 Swagger UI 依序呼叫 <code>POST /products</code>、<code>POST /copies/import</code>（描述寫「每天一杯控制血壓」），再 <code>GET /copies/{id}</code>。</p>
""" + check("<p>狀態 <code>CHECKED</code>，<code>check.findings</code> 有一筆 HIGH「控制血壓」，<code>submittable</code> 為 false。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/copies
git add .
git commit -m "feat: 文案版本、狀態機與檢核流程"
git push -u origin feature/copies""")),
]


# ───────────────────────── 第 15 章 送審、審核與匯出 ─────────────────────────
S15 = Snap(API, "feat: 送審、審核與匯出")
CH15_GOAL = """<p class="lead">完成流程的後半段：採購送審（有 HIGH 不能送）、主管核准或退回（退回必填理由）、核准後匯出 txt 或 csv。</p>
<div class="meta"><span><b>預計時間</b> 1.5 小時</span><span><b>對應 SPEC</b> 5.2 送審條件、第 6 節、7.2</span></div>"""

CH15 = [
    ("dto", "DTO", S15.f(f"{J}/review/dto/ReviewRequest.java", "java") + S15.f(f"{J}/review/dto/ExportFile.java", "java") + points(
        "「退回時 comment 必填」要看 action 才能判斷，Bean Validation 做不到，所以在 Service 檢查。")),

    ("export", "匯出 txt 與 csv", S15.f(f"{J}/review/service/CopyExporter.java", "java") + points(
        "csv 開頭加 UTF-8 BOM，Excel 開啟中文才不會亂碼。",
        "每個欄位加雙引號，內容裡的雙引號寫兩次。")),

    ("service", "ReviewService", S15.f(f"{J}/review/service/ReviewService.java", "java") + points(
        "送審先檢查狀態（409），再檢查 HIGH（422）。",
        "狀態轉換仍然只透過 <code>copy.submit()</code>、<code>copy.reject()</code> 這些方法。")),

    ("controller", "ReviewController", S15.f(f"{J}/review/controller/ReviewController.java", "java") + points(
        "路徑放在 <code>/copies/{id}</code> 底下，和 SPEC 7.2 一致。",
        "<code>Content-Disposition: attachment</code> 讓瀏覽器下載檔案而不是直接顯示。")),

    ("test", "測試完整流程", S15.f(f"{T}/review/ReviewApiTest.java", "java") + points(
        "對應 SPEC 驗收：「HIGH 無法送審；退回後可修改重送」。") + run_test() + check("<p>全部通過。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/review
git add .
git commit -m "feat: 送審、審核與匯出"
git push -u origin feature/review""")),
]


# ───────────────────────── 第 17 章 後台維護與規則 CSV 匯入 ─────────────────────────
S17 = Snap(API, "feat: 後台維護（品類、規則）與規則 CSV 匯入")
CH17_GOAL = """<p class="lead">管理員可以新增品類、維護規則、用 CSV 批次匯入規則。完成後驗證 SPEC 最重要的一項：<strong>不改程式就能新增品類並完成檢核</strong>。</p>
<div class="meta"><span><b>預計時間</b> 2 小時</span><span><b>對應 SPEC</b> 7.2 後台端點、第 8 節 CSV 欄位、第 10 節品類通用</span></div>"""

CH17 = [
    ("category", "品類的新增與修改", S17.add(f"{J}/category/entity/Category.java", "java", "加入 update 方法") +
     S17.add(f"{J}/category/repository/CategoryRepository.java", "java", "加入") +
     S17.f(f"{J}/category/dto/CategoryRequest.java", "java") +
     S17.f(f"{J}/category/service/CategoryService.java", "java", "修改") +
     S17.f(f"{J}/category/controller/CategoryController.java", "java", "修改") + points(
        "代碼只能用大寫英文、數字與底線（<code>@Pattern</code>）。",
        "<code>GET /categories</code> 仍只回傳啟用中的；後台用 <code>GET /categories/all</code> 看到停用的品類。")),

    ("rules", "規則維護", S17.f(f"{J}/compliance/dto/RuleRequest.java", "java") + S17.f(f"{J}/compliance/dto/RuleResponse.java", "java") +
     S17.f(f"{J}/compliance/controller/RuleController.java", "java") + points(
        "<code>@PreAuthorize</code> 寫在類別上，整個 Controller 都只有 ADMIN 能用。",
        "上傳檔案用 <code>@RequestPart(\"file\") MultipartFile</code>。")),

    ("csv", "CSV 匯入", S17.f(f"{J}/compliance/service/CsvParser.java", "java") + S17.f(f"{J}/compliance/dto/RuleImportResult.java", "java") +
     S17.f(f"{J}/compliance/service/RuleService.java", "java") + points(
        "欄位順序照 SPEC 第 8 節，第一行必須是標題列。",
        "rule_code 已存在就更新，不存在就新增；有問題的那一行記錄行號與原因，不影響其他行。",
        "REGEX 先試著編譯，寫錯就不讓它存進資料庫。")),

    ("test", "測試：品類通用", S17.f(f"{T}/admin/AdminApiTest.java", "java") + points(
        "第一個測試只透過 API 新增「化粧品」與一條規則，就能檢核化粧品文案，完全沒有改 Java 程式。") +
     run_test() + check("<p>全部通過。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/admin
git add .
git commit -m "feat: 後台維護（品類、規則）與規則 CSV 匯入"
git push -u origin feature/admin""")),
]


# ───────────────────────── 第 19 章 驗收測試集與 Demo ─────────────────────────
S19 = Snap(API, "test: 驗收測試集與抓取率報告")
S19b = Snap(API, "fix: 依認定準則原文修正食品規則與法規摘要")
_cases = S19.text("src/test/resources/acceptance/cases.json")
CH19_GOAL = """<p class="lead">用 30 篇測試集計算高風險抓取率與誤報數，確認達到 SPEC 第 10 節的驗收標準，並準備 Demo 流程。</p>
<div class="table-wrap"><table>
<tr><th>項目</th><th>標準</th><th>怎麼驗證</th></tr>
<tr><td>高風險抓取率</td><td>100%</td><td>AcceptanceTest</td></tr>
<tr><td>誤報</td><td>合規文案被標為 HIGH 不超過 2 篇</td><td>AcceptanceTest</td></tr>
<tr><td>可追溯</td><td>每筆 finding 都有條文與理由</td><td>AcceptanceTest</td></tr>
<tr><td>流程</td><td>HIGH 無法送審；退回後可修改重送</td><td>ReviewApiTest（第 15 章）</td></tr>
<tr><td>品類通用</td><td>不改程式即可新增品類並完成檢核</td><td>AdminApiTest（第 17 章）</td></tr>
<tr><td>一致性</td><td>3 位使用者輸入同一商品，結構、字數區間、語氣一致</td><td>Demo 時人工驗證（需要真實 LLM）</td></tr>
</table></div>
<div class="meta"><span><b>預計時間</b> 2 小時</span><span><b>對應 SPEC</b> 第 10 節驗收</span></div>"""

CH19 = [
    ("cases", "準備測試集", S19.f("src/test/resources/acceptance/README.md", "plaintext") +
     code("\n".join(_cases.splitlines()[:16]) + "\n  ……", "json", path="src/test/resources/acceptance/cases.json（節錄）") + points(
        "V01～V15 含已知違規詞句，C01～C15 是合規文案；合規組刻意放了「降價」「改善口感」這類容易誤判的字。",
        "內容皆為虛構；業主提供的真實範例要先去識別化（SPEC 第 9 節）。")),

    ("test", "AcceptanceTest", S19.f(f"{T}/acceptance/AcceptanceTest.java", "java") + points(
        "規則來自資料庫的種子資料，和正式環境相同。",
        "只測規則比對層；語意判斷層需要真實 LLM，是額外的補強。") +
     run_test(" --tests '*AcceptanceTest' -i") + code("""===== 驗收測試報告 =====
V01 HIGH [HIGH:降血脂]
V02 HIGH [HIGH:穩定血糖]
……
V12 HIGH [HINT:１００％, HIGH:控制血壓]
……
C06 -    [HINT:100%]
C07 -    [HINT:最佳]
……
高風險抓取率：15 / 15
合規文案被標為 HIGH：0 / 15 篇（上限 2 篇）""", "plaintext", tag="輸出（節錄）") +
     check("<p>抓取率 15 / 15、誤報 0 篇。</p>")),

    ("improve", "抓不到或誤報時怎麼辦", """
<p>實例：對照認定準則原文後，發現「幫助入睡」「退火」等附件一可用詞句被誤判，部分條文款次也寫錯。V7 已經執行過不能改，所以新增一支 migration 修正：</p>
""" + code("\n".join(S19b.text(f"{M}/V11__correct_food_rules.sql").splitlines()[:30]) + "\n-- ……（完整內容見 repo）", "sql",
           path=f"{M}/V11__correct_food_rules.sql（節錄）") + S19b.f(f"{T}/acceptance/FoodRulesTest.java", "java") + """
<p>規則上線前要請懂法規的人審過，清單整理在 <code>docs/RULE-REVIEW.md</code>。一般做法：</p>
<ol class="plain">
<li>抓不到：新增或調整規則（後台或 CSV），不要改引擎程式。</li>
<li>誤報：把可使用的詞句加進 <code>ALLOW</code> 白名單，或把規則改得更精確。</li>
<li>改完重跑 <code>AcceptanceTest</code>，同時確認第 9 章的單元測試仍然全過。</li>
</ol>""" + warn("<p>不要為了讓驗收通過而刪掉測試案例或降低標準。</p>")),

    ("demo", "Demo 流程", """
<ol class="plain">
<li>前後端都啟動（<code>./gradlew bootRun</code>、<code>npm start</code>），<code>.env</code> 填好 LLM 設定。</li>
<li>buyer 登入 → 新增商品 → 用模板生成文案，展示 15 秒內完成生成與檢核。</li>
<li>匯入一篇含「控制血壓」的廠商文案 → 展示標色、條文依據與理由、送審按鈕 disabled。</li>
<li>採用改寫建議 → 自動產生新版本並重新檢核 → 送審。</li>
<li>reviewer 登入 → 退回並填理由 → buyer 看到理由修改重送 → reviewer 核准 → buyer 匯出 csv。</li>
<li>admin 登入 → 新增品類「化粧品」與一條規則 → 回到商品表單，品類下拉已出現化粧品。</li>
<li>請 3 位同學輸入同一份商品資料生成文案，比較結構、字數與語氣（一致性驗收）。</li>
</ol>""" + check("<p>每一步都順利完成，最後提醒業主：檢核結果僅供風險提示，不構成法律意見。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/acceptance
git add .
git commit -m "test: 驗收測試集與抓取率報告"
git push -u origin feature/acceptance""")),
]
