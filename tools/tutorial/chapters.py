"""第 0～2 章內容。每步：目的一兩句、程式碼、重點 2～3 點、檢查點。"""
import pathlib as _pl
HERE = _pl.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
import base64
from common import code, file_block, term, box, trouble
from tutsite import step, points

API = str(ROOT)
WEB = str(ROOT.parent / "copy-compliance-web")
J = "src/main/java/com/example/copycompliance"
T = "src/test/java/com/example/copycompliance"
CL = "src/app/features/admin/category-list"
SHOT = str(HERE / "shots" / "category-page.png")


# 第 1、2 章的程式碼取自各自完成時的 commit（後面章節有修改到其中幾個檔案）
from gitsrc import Snap
_CH1 = Snap(API, "feat: 建立 Spring Boot 專案與品類查詢 API")
_CH2 = Snap(WEB, "feat: 建立 Angular 專案與品類列表頁")


def api(rel, lang):
    return _CH1.f(rel, lang)


def web(rel, lang):
    return _CH2.f(rel, lang)


def check(html):
    return box("check", "檢查點", html)


def warn(html):
    return box("warn", "注意", html)


def build(steps):
    """steps: [(id, 標題, 內容)] → (步驟 HTML, [(id, 標題)])"""
    body = "".join(step(sid, i, t, b) for i, (sid, t, b) in enumerate(steps, 1))
    return body, [(sid, t) for sid, t, _ in steps]


# ───────────────────────── 第 0 章 環境準備 ─────────────────────────
CH0_GOAL = """<p class="lead">把整門課需要的工具一次裝好。只要做一次，之後每一章都直接開始寫程式。</p>"""

CH0 = [
    ("folders", "準備專案資料夾", """
<p>前後端是兩個 Git repo，放在同一個上層資料夾，教學裡的路徑都以這個結構為準：</p>
<div class="tree">workspace/
├── copy-compliance-api/   <span class="c">後端（Spring Boot）</span>
└── copy-compliance-web/   <span class="c">前端（Angular）</span></div>
""" + term("""mkdir workspace && cd workspace
git clone <後端 repo 網址> copy-compliance-api
git clone <前端 repo 網址> copy-compliance-web""") + points(
        "兩個 repo 一開始只有 <code>README.md</code>、<code>CLAUDE.md</code>、<code>docs/SPEC.md</code>。",
        "<code>docs/SPEC.md</code> 是規格書，API 路徑和欄位名稱一律照它寫。")),

    ("java", "安裝 JDK 21", """
<p>安裝 <a href="https://adoptium.net" target="_blank" rel="noopener">Eclipse Temurin 21</a>。Gradle 不用另外裝，專案會附 <code>gradlew</code>。</p>
""" + term("java -version") + check("<p>第一行出現 <code>21</code>。如果是 17 或更舊，要把 <code>JAVA_HOME</code> 改成 21 的安裝路徑。</p>")),

    ("mysql", "安裝 MySQL 8", """
<p>二選一：安裝 <a href="https://dev.mysql.com/downloads/mysql/" target="_blank" rel="noopener">MySQL Community Server 8</a>，或用 Docker 執行：</p>
""" + term("""docker run -d --name cc-mysql -p 3306:3306 \\
  -e MYSQL_ROOT_PASSWORD=root \\
  mysql:8 --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci""") + points(
        "記下 root 密碼，第 1 章設定 <code>.env</code> 會用到。",
        "想用圖形介面操作資料庫，可以裝 MySQL Workbench 或 DBeaver。") +
        check("<p>能用 <code>mysql -u root -p</code> 或圖形工具連上資料庫。</p>")),

    ("node", "安裝 Node.js 與 Angular CLI", """
<p>安裝 <a href="https://nodejs.org" target="_blank" rel="noopener">Node.js 22 LTS</a>，再用 npm 安裝 Angular CLI <strong>19 版</strong>：</p>
""" + term("""node -v
npm install -g @angular/cli@19
ng version""") + check("<p><code>node -v</code> 顯示 <code>v22.x</code>，<code>ng version</code> 顯示 <code>Angular CLI: 19.2.x</code>。</p>") +
        trouble("Windows 出現「已停用指令碼執行」", "<p>用系統管理員開 PowerShell 執行 <code>Set-ExecutionPolicy -Scope CurrentUser RemoteSigned</code>，或改用命令提示字元。</p>")),

    ("ide", "安裝 Eclipse、VS Code 與 Git", """
<div class="table-wrap"><table>
<tr><th>工具</th><th>用途</th></tr>
<tr><td><a href="https://www.eclipse.org/downloads/packages/" target="_blank" rel="noopener">Eclipse IDE for Enterprise Java and Web Developers</a>（最新版）</td><td>寫後端 Java</td></tr>
<tr><td>VS Code ＋ Angular Language Service 擴充</td><td>寫前端 TypeScript</td></tr>
<tr><td>Git</td><td>版本控制</td></tr>
</table></div>
<h3>Eclipse 第一次啟動後的設定</h3>
<ol class="plain">
<li><strong>Window → Preferences → General → Workspace</strong>：Text file encoding 選 Other → <code>UTF-8</code>。</li>
<li><strong>Window → Preferences → Java → Installed JREs</strong>：按 Add 加入 JDK 21 的安裝資料夾，並把它打勾設為預設。</li>
<li><strong>Window → Preferences → Java → Compiler</strong>：Compiler compliance level 選 <code>21</code>。</li>
</ol>
""" + warn("<p>Windows 版 Eclipse 預設編碼是 MS950，沒改成 UTF-8 的話，中文註解、SQL 裡的「食品」和測試名稱都會變亂碼。</p>") + points(
        "要選 Enterprise Java and Web Developers 版本，它內建 Gradle 外掛（Buildship），可以直接匯入 Gradle 專案。",
        "Java 21 需要 Eclipse 2023-12 以後的版本，下載最新版就沒問題。",
        "Windows 的命令提示字元要把教學裡的 <code>./gradlew</code> 換成 <code>gradlew</code>。",
             "網路上很多 Spring Boot 3 和舊版 Angular 的範例，寫法和本課不同，照抄前先對照本教學。")),
]


# ───────────────────────── 第 1 章 後端：品類 API ─────────────────────────
CH1_GOAL = """<p class="lead">建立 Spring Boot 4.2 專案、連上 MySQL，做出第一支 API <code>GET /api/v1/categories</code>。完成後瀏覽器會看到：</p>
""" + code('''[
  { "id": 1, "code": "FOOD", "name": "食品",
    "legalSummary": "依《食品安全衛生管理法》第 28 條……",
    "brandGuide": "語氣親切、具體……", "enabled": true }
]''', "json", tag="完成後的 API 回應") + """
<div class="flow">
  <div class="node"><b>Controller</b><span>接收請求</span></div><div class="arrow">→</div>
  <div class="node"><b>Service</b><span>商業邏輯</span></div><div class="arrow">→</div>
  <div class="node"><b>Repository</b><span>產生 SQL</span></div><div class="arrow">→</div>
  <div class="node"><b>MySQL</b><span>categories 表</span></div>
</div>
<div class="meta"><span><b>預計時間</b> 2 小時</span><span><b>先完成</b> 第 0 章</span></div>"""

CH1 = [
    ("database", "建立資料庫", code("CREATE DATABASE copy_compliance CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;", "sql", tag="SQL") +
     points("一定要用 <code>utf8mb4</code>，文案裡的 emoji 才存得進去。")),

    ("initializr", "用 Spring Initializr 產生專案", """
<p>到 <a href="https://start.spring.io" target="_blank" rel="noopener">start.spring.io</a> 填寫下表，下載後解壓縮到 <code>copy-compliance-api</code>（和 <code>docs/</code> 放一起）：</p>
<div class="table-wrap"><table>
<tr><th>欄位</th><th>填入</th></tr>
<tr><td>Project / Language</td><td>Gradle - Groovy / Java</td></tr>
<tr><td>Spring Boot</td><td>4.2.0</td></tr>
<tr><td>Group / Artifact / Package</td><td><code>com.example</code> / <code>copy-compliance-api</code> / <code>com.example.copycompliance</code></td></tr>
<tr><td>Java</td><td>21</td></tr>
<tr><td>Dependencies</td><td>Spring Web、Spring Data JPA、Validation、MySQL Driver、Flyway Migration、H2 Database</td></tr>
</table></div>
<p>把 <code>build.gradle</code> 的 H2 改成只在測試使用，並拿掉 <code>h2console</code>：</p>
""" + api("build.gradle", "groovy") + points(
        "H2 是記憶體資料庫，測試時用它，跑測試就不需要 MySQL。",
        "Spring Boot 4 改了套件名稱：Web 是 <code>starter-webmvc</code>，Flyway 要用 <code>starter-flyway</code>，JSON 改用 Jackson 3（<code>tools.jackson</code>）。網路上 3.x 的範例不能直接照抄。") +
     """<h3>匯入 Eclipse</h3>
<ol class="plain">
<li><strong>File → Import → Gradle → Existing Gradle Project</strong>，Project root directory 選 <code>copy-compliance-api</code> 資料夾，按 Finish。</li>
<li>之後每次改 <code>build.gradle</code>，都要在專案上按右鍵 → <strong>Gradle → Refresh Gradle Project</strong>，Eclipse 才會下載新套件。</li>
</ol>
<p>也可以在終端機確認能編譯：</p>
""" + term("./gradlew compileJava") + check("<p>出現 <code>BUILD SUCCESSFUL</code>（第一次要下載套件，會比較久）。Eclipse 的 Problems 視窗沒有紅色錯誤。</p>") +
     trouble("Eclipse 匯入後一堆紅色錯誤，但終端機編譯成功", "<p>通常是 Eclipse 用的 JDK 不是 21。到 Window → Preferences → Java → Installed JREs 確認預設是 JDK 21，再對專案做 Refresh Gradle Project。</p>")),

    ("config", "設定 .env 與 application.yml", """
<p>密碼不能寫進程式，也不能 commit。範例檔 <code>.env.example</code> 要 commit，真正的 <code>.env</code> 不 commit：</p>
""" + api(".env.example", "ini") + term("cp .env.example .env    # 再把帳號密碼改成自己的") + """
<p>在 <code>.gitignore</code> 最上面加入 <code>.env</code>，刪掉 <code>application.properties</code>，改用：</p>
""" + api("src/main/resources/application.yml", "yaml") + points(
        "<code>${DB_URL}</code> 會從環境變數或 <code>.env</code> 取值，同一份程式換台電腦只要換 <code>.env</code>。",
        "<code>ddl-auto: validate</code>：資料表由 Flyway 建，Hibernate 只檢查 Entity 和資料表有沒有對上。",
        "YAML 用兩個空白縮排，不能用 Tab。")),

    ("migration", "用 Flyway 建立資料表", """
<p>SQL 檔放在 <code>src/main/resources/db/migration/</code>，Flyway 啟動時會依版本號執行。欄位照 SPEC 第 4 節：</p>
""" + api("src/main/resources/db/migration/V1__create_categories.sql", "sql") +
     api("src/main/resources/db/migration/V2__seed_food_category.sql", "sql") + points(
        "檔名是 <code>V版本號__說明.sql</code>，中間是<strong>兩個</strong>底線。",
        "品類是資料不是程式，程式裡不能出現 <code>if (code.equals(\"FOOD\"))</code>。") +
     warn("<p>執行過的 migration 不能再修改，否則啟動會出現 <code>Validate failed</code>。要調整就新增 V3。</p>")),

    ("layers", "建立分層的套件結構", """
<div class="tree">com/example/copycompliance/
├── common/entity/<span class="new">BaseEntity.java</span>
└── category/
    ├── entity/<span class="new">Category.java</span>                <span class="c">對應資料表</span>
    ├── repository/<span class="new">CategoryRepository.java</span>  <span class="c">存取資料庫</span>
    ├── dto/<span class="new">CategoryResponse.java</span>           <span class="c">回給前端的格式</span>
    ├── service/<span class="new">CategoryService.java</span>        <span class="c">商業邏輯</span>
    └── controller/<span class="new">CategoryController.java</span>  <span class="c">API 入口</span></div>
<p>在 Eclipse 對 <code>src/main/java</code> 底下的 <code>com.example.copycompliance</code> 按右鍵 → <strong>New → Package</strong> 建立套件，再對套件按右鍵 → <strong>New → Class</strong>（或 Record、Interface）新增檔案。</p>
""" + points("套件先依功能分（<code>category/</code>），功能裡再依職責分層。",
             "Controller 不放邏輯、Entity 不直接回給前端，這兩條規則後面每章都會遵守。")),

    ("entity", "Entity", api(f"{J}/common/entity/BaseEntity.java", "java") + api(f"{J}/category/entity/Category.java", "java") + points(
        "每個欄位對應 V1 SQL 的一個欄位；Java 用 camelCase、資料表用 snake_case，名稱不同時用 <code>@Column(name = ...)</code>。",
        "<code>BaseEntity</code> 放所有表共用的 <code>created_at</code>、<code>updated_at</code>，由 Hibernate 自動填。",
        "JPA 需要無參數建構子，設成 <code>protected</code> 避免被誤用。")),

    ("repository", "Repository", api(f"{J}/category/repository/CategoryRepository.java", "java") + points(
        "不用寫 SQL，Spring Data JPA 依方法名稱產生：<code>findByEnabledTrueOrderByIdAsc</code> → <code>WHERE enabled = true ORDER BY id</code>。",
        "繼承 <code>JpaRepository</code> 就有 <code>findAll</code>、<code>findById</code>、<code>save</code> 等方法。")),

    ("dto", "DTO", api(f"{J}/category/dto/CategoryResponse.java", "java") + points(
        "<code>record</code> 會自動產生建構子與讀取方法，適合只裝資料的類別。",
        "JSON 欄位名稱就是 record 的參數名稱，必須和 SPEC 一致（<code>legalSummary</code>）。")),

    ("service", "Service", api(f"{J}/category/service/CategoryService.java", "java") + points(
        "依賴從建構子傳入（依賴注入），不自己 <code>new</code>。",
        "Entity 轉 DTO 在 Service 做完，Controller 拿到的就是可以直接回傳的資料。")),

    ("controller", "Controller", api(f"{J}/category/controller/CategoryController.java", "java") + points(
        "路徑 <code>/api/v1/categories</code> 照 SPEC 第 7 節，前端會照這個網址呼叫。",
        "還沒有登入功能，第 4 章加入 Spring Security 後這支 API 會自動受保護；第 17 章會再加上後台新增、修改品類的 API。")),

    ("run", "啟動並呼叫 API", term("./gradlew bootRun") + """
<p>在 Eclipse 裡啟動也可以：對 <code>CopyComplianceApiApplication.java</code> 按右鍵 → <strong>Run As → Java Application</strong>，log 會出現在 Console 視窗，按紅色方塊停止。</p>
<p>看到 <code>Started CopyComplianceApiApplication</code> 後，打開 <a href="http://localhost:8080/api/v1/categories" target="_blank" rel="noopener">http://localhost:8080/api/v1/categories</a>。</p>
""" + check("<p>看到本章開頭的 JSON。log 裡有 <code>Successfully applied 2 migrations</code>。按 <kbd>Ctrl</kbd>+<kbd>C</kbd> 停止。</p>") +
     trouble("Access denied for user", "<p><code>.env</code> 帳密錯誤，或 <code>.env</code> 不在專案根目錄。等號兩邊不要有空白。</p>") +
     trouble("Could not resolve placeholder 'DB_URL'", "<p>找不到 <code>.env</code>。Windows 注意檔名不能是 <code>.env.txt</code>。</p>") +
     trouble("Schema-validation: missing table [categories]", "<p>Flyway 沒執行：檢查 SQL 檔的位置、檔名的兩個底線，以及 build.gradle 有沒有 <code>starter-flyway</code> 與 <code>flyway-mysql</code>。</p>") +
     trouble("Port 8080 was already in use", "<p>上一次的 bootRun 沒關掉，關掉後再執行。</p>")),

    ("test", "撰寫測試", """
<p>測試用設定放在 <code>src/test/resources/application.yml</code>，它會取代 main 的同名檔，改用 H2：</p>
""" + api("src/test/resources/application.yml", "yaml") +
     api(f"{T}/category/CategoryRepositoryTest.java", "java") +
     api(f"{T}/category/CategoryServiceTest.java", "java") +
     api(f"{T}/category/CategoryControllerTest.java", "java") + points(
        "Repository 測試真的執行 SQL（H2＋Flyway）；Service 測試用 Mockito 假造 Repository；Controller 測試用 MockMvc 檢查網址與 JSON 欄位。",
        "方法名稱用英文、<code>@DisplayName</code> 寫中文，中文方法名稱在部分電腦會讓測試報告產生失敗。",
        "測試失敗時修程式，不要刪測試或放寬檢查。") +
     term("./gradlew test") + """
<p>在 Eclipse 裡：對 <code>src/test/java</code> 按右鍵 → <strong>Run As → JUnit Test</strong>。JUnit 視窗出現綠色長條代表全部通過，紅色時點兩下失敗的測試就會跳到出錯的那一行。</p>
""" + check("<p><code>BUILD SUCCESSFUL</code>，<code>build/reports/tests/test/index.html</code> 顯示 6 個測試通過。關掉 MySQL 也能跑。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/category-api
git status        # 確認沒有 .env
git add .
git commit -m "feat: 新增品類查詢 API"
git push -u origin feature/category-api""") +
     warn("<p><code>.env</code> 出現在 <code>git status</code> 裡就先停下來修 <code>.gitignore</code>。密碼推上 GitHub 後，刪檔也還留在歷史紀錄。</p>")),

    ("practice", "練習題", """
<ol class="plain">
<li>新增 <code>V3__seed_cosmetic_category.sql</code> 加入「化粧品」，重新啟動後 API 回傳兩筆。你沒有改任何 Java 程式。</li>
<li>把化粧品的 <code>enabled</code> 改成 false，API 還會回傳它嗎？是哪一行程式決定的？</li>
<li>把 DTO 的 <code>legalSummary</code> 暫時改名，執行測試，讀懂失敗訊息後改回來。</li>
</ol>""" + check("<p>本章完成：API 能回傳品類、測試全過、<code>.env</code> 沒被 commit。下一章前端要呼叫這支 API，後端請保持執行。</p>")),
]


# ───────────────────────── 第 2 章 前端：品類列表頁 ─────────────────────────
_shot = "data:image/png;base64," + base64.b64encode(open(SHOT, "rb").read()).decode()
CH2_GOAL = """<p class="lead">建立 Angular 19 專案，呼叫第 1 章的 API，把品類顯示成表格。完成後的畫面：</p>
<figure class="shot"><img src=\"""" + _shot + """\" alt="品類維護頁：標題列下方的表格有一列 FOOD 食品，顯示法規摘要與啟用狀態" width="1100" height="620"><figcaption>http://localhost:4200/admin/categories</figcaption></figure>
<div class="flow">
  <div class="node"><b>元件</b><span>顯示表格</span></div><div class="arrow">→</div>
  <div class="node"><b>CategoryService</b><span>呼叫 API</span></div><div class="arrow">→</div>
  <div class="node"><b>proxy</b><span>/api 轉給 8080</span></div><div class="arrow">→</div>
  <div class="node"><b>後端</b><span>第 1 章的 API</span></div>
</div>
<div class="meta"><span><b>預計時間</b> 2 小時</span><span><b>先完成</b> 第 1 章（後端要在執行中）</span></div>"""

CH2 = [
    ("new", "建立 Angular 專案", """
<p>在 <code>workspace</code> 資料夾執行（如果說資料夾已存在，先在別處產生再複製進去，不要覆蓋 README）：</p>
""" + term("ng new copy-compliance-web --style=scss --routing --ssr=false --skip-git") + """
<p>把 <code>angular.json</code> 的 <code>"prefix": "app"</code> 改成 <code>"prefix": "cc"</code>，之後產生的元件 selector 都會是 <code>cc-xxx</code>。</p>
""" + points("Angular 19 的元件預設就是 standalone，不建立 NgModule。",
             "看到舊教學的 <code>@Input()</code>、<code>*ngIf</code>、建構子注入，要換成 <code>input()</code>、<code>@if</code>、<code>inject()</code>。")),

    ("material", "加入 Angular Material", term("""cd copy-compliance-web
ng add @angular/material@19
npm install @angular/animations@^19.2.0""") + """
<p>主題選 Azure/Blue、typography 選 Yes、animations 選 Include and enable。再把 <code>index.html</code> 改成中文與 <code>&lt;cc-root&gt;</code>：</p>
""" + web("src/index.html", "xml") + points(
        "<code>@angular/animations</code> 有時不會被自動安裝，少了它建置會失敗，所以直接裝。")),

    ("proxy", "設定 proxy", """
<p>前端在 4200、後端在 8080，瀏覽器不允許跨 port 呼叫（CORS）。開發時讓前端伺服器把 <code>/api</code> 轉給後端：</p>
""" + web("proxy.conf.json", "json") + code('''"serve": {
  "builder": "@angular-devkit/build-angular:dev-server",
  "options": { "proxyConfig": "proxy.conf.json" },
  ...
}''', "json", path="angular.json（節錄）") + points("改了 proxy 設定要重新執行 <code>npm start</code> 才會生效。")),

    ("config", "啟用 HttpClient", web("src/app/app.config.ts", "typescript") + points(
        "加了 <code>provideHttpClient()</code>，service 才能注入 <code>HttpClient</code>。")),

    ("models", "定義 API 型別", """
<p>所有 API 型別集中在 <code>core/api/models.ts</code>，欄位名稱和後端 JSON 一字不差：</p>
""" + web("src/app/core/api/models.ts", "typescript") + points(
        "Java <code>Long</code> 對應 TypeScript <code>number</code>；可能是 null 的欄位寫成 <code>string | null</code>。",
        "元件裡不能臨時定義 API 型別，後端改欄位時只要改這一個檔案。")),

    ("service", "寫 CategoryService", web("src/app/core/api/api.config.ts", "typescript") + web("src/app/core/api/category.service.ts", "typescript") + points(
        "元件不直接用 <code>HttpClient</code>，一律透過 <code>core/api</code> 的 service。",
        "<code>http.get</code> 回傳 <code>Observable</code>，要有人 <code>subscribe()</code> 才會真的送出請求。")),

    ("component", "做品類列表頁", term("ng generate component features/admin/category-list") +
     web(f"{CL}/category-list.component.ts", "typescript") +
     web(f"{CL}/category-list.component.html", "xml") +
     web(f"{CL}/category-list.component.scss", "scss") + points(
        "畫面狀態用 <code>signal()</code>：<code>.set()</code> 修改、<code>loading()</code> 讀取，值一變畫面就更新。",
        "載入中、失敗、沒資料、有資料四種畫面都要處理，用 <code>@if / @else if</code> 切換。",
        "用到的 Material 元件要加進元件的 <code>imports</code>，例如 <code>MatTableModule</code>。")),

    ("routes", "設定路由與外框", web("src/app/app.routes.ts", "typescript") +
     web("src/app/app.component.ts", "typescript") + web("src/app/app.component.html", "xml") +
     web("src/app/app.component.scss", "scss") + web("src/styles.scss", "scss") + points(
        "<code>loadComponent</code> 是延遲載入：進到這個網址才下載這頁的程式。",
        "首頁暫時導到品類頁；第 6 章做完角色選單後改成依角色導向，<code>/admin/*</code> 也會加上權限檢查；第 18 章會在這一頁加上新增與編輯。")),

    ("run", "啟動並查看畫面", term("""# 終端機 1（copy-compliance-api）
./gradlew bootRun
# 終端機 2（copy-compliance-web）
npm start""") + check("""<p>打開 <a href="http://localhost:4200" target="_blank" rel="noopener">http://localhost:4200</a> 看到本章開頭的畫面。按 <kbd>F12</kbd> → Network 能看到 <code>categories</code> 請求。</p>
<p>關掉後端再重新整理，畫面要顯示「無法取得品類資料」。</p>""") +
     trouble("畫面一片空白", "<p><code>index.html</code> 的 <code>&lt;cc-root&gt;</code> 和根元件 selector 不一致。</p>") +
     trouble("後端有開，卻顯示「無法取得品類資料」", "<p>proxy 沒生效：確認 <code>proxyConfig</code> 加在 <code>serve.options</code>，然後重新執行 <code>npm start</code>。</p>") +
     trouble("Can't bind to 'dataSource'", "<p>元件 <code>imports</code> 少了 <code>MatTableModule</code>。</p>")),

    ("test", "撰寫單元測試", web("src/app/core/api/category.service.spec.ts", "typescript") +
     web(f"{CL}/category-list.component.spec.ts", "typescript") +
     web("src/app/app.component.spec.ts", "typescript") + points(
        "測試不打真的後端：service 測試用 <code>HttpTestingController</code> 攔下請求並回假資料。",
        "元件測試用 <code>jasmine.createSpyObj</code> 做假的 service，分別測有資料、沒資料、API 失敗。",
        "<code>fixture.detectChanges()</code> 會執行 <code>ngOnInit</code> 並更新畫面，之後才能檢查畫面。") +
     term("npm test") + check("<p>Chrome 自動開啟，終端機顯示 <code>TOTAL: 5 SUCCESS</code>。只跑一次可用 <code>npm test -- --watch=false</code>。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/category-list
git add .
git commit -m "feat: 建立 Angular 專案與品類列表頁"
git push -u origin feature/category-list""") + points(
        "<code>node_modules/</code> 不 commit；<code>package-lock.json</code> 要 commit，組員 <code>npm install</code> 才會裝到相同版本。")),

    ("practice", "練習題", """
<ol class="plain">
<li>做完第 1 章練習 1（新增化粧品）後重新整理頁面：表格多一列，前端一行都沒改。</li>
<li>在表格加上「品牌規範」欄位，並補一個測試檢查它有顯示。</li>
<li>把 service 的網址暫時改錯，執行測試，讀懂錯誤訊息後改回來。</li>
</ol>""" + check("<p>本章完成：前後端打通、後端關掉時有錯誤訊息、測試全過。下一階段開始做登入與權限。</p>")),
]
