"""延伸第 20、21 章（前後端都有）。

程式碼取自 git commit：P20／W20 是「核准後產生圖文 prompt」，P21／W21 是商品圖檢核，WP 是前端 UI 打磨。
只節錄部分內容的區塊直接寫在這裡。
"""
from common import code, term, trouble
from gitsrc import API, WEB, J, T, Snap, check, shot, warn
from tutsite import points

A = "src/app"
P20 = Snap(API, "feat: 核准後產生圖文 prompt")
W20 = Snap(WEB, "feat: 核准後產生圖文 prompt")
P21 = Snap(API, "feat: 商品圖檢核（圖上文字與畫面元素）")
W21 = Snap(WEB, "feat: 商品圖上傳與檢核結果顯示")
WP = Snap(WEB, "feat: UI/UX polish across all pages")


# ───────────────────────── 第 20 章 延伸：圖文 prompt ─────────────────────────
CH20_GOAL = ("""<p class="lead">主管核准文案後，依定稿與品類的圖片風格規範產生圖文 prompt，貼到 AI 繪圖工具就能生出含標題與賣點、風格一致的商品圖。</p><div class="meta"><span><b>預計時間</b> 3 小時</span><span><b>對應 SPEC</b> 後端 5.3、7.2；前端 4.4、4.7</span></div>""")

CH20 = [
    ("design", "設計：為什麼核准後才產生", """<p>目標：主管核准文案後，按一個按鈕就得到一段 prompt，貼到 AI 繪圖工具（Gemini、ChatGPT、Ideogram…）就能生出<strong>含標題與賣點文字</strong>、而且同品類風格一致的商品圖。</p>
<div class="table-wrap"><table>
<tr><th>問題</th><th>做法</th></tr>
<tr><td>圖上的文字也是廣告宣稱，要合法</td><td>只有 <code>APPROVED</code> 才能產生：文字已經過檢核與主管核准</td></tr>
<tr><td>LLM 可能把字改掉，甚至加上「降血脂」</td><td>LLM 只寫英文「畫面描述」；標題與賣點由程式<strong>原封不動</strong>附加在最後，LLM 碰不到</td></tr>
<tr><td>每張圖風格不一樣</td><td>品類新增「圖片風格規範」，每次都帶進提示詞</td></tr>
<tr><td>不能在 service 寫死食品的風格</td><td>風格規範是資料庫資料，後台可編輯（品類通用）</td></tr>
</table></div>
""" +
     code("""主管核准 ──► 按「產生圖文 prompt」
              │
              ├─ LLM：品類風格規範＋法規摘要＋文案 ──► {"scene": "英文畫面描述"}
              │
              └─ 程式：scene ＋「Headline: 「標題」」「Labels: 「賣點1」 …」 ──► 存到該版本 image_prompt""", "plaintext", tag="流程") +
     """
""" +
     points(
        "免費的產圖 API 不穩定（常被取消免費額度），所以本章只產生 prompt，由使用者貼到網頁版繪圖工具；不在後端串產圖 API。",
        "image_prompt 存在 copy_versions 上：它是依該版本產生的附加資料，不是文案內容，所以可以重新產生，不違反「文案不可覆寫」。")),

    ("migration", "資料表：Flyway migration", P20.f("src/main/resources/db/migration/V15__image_prompt.sql", "sql") +
     """
""" +
     points(
        "品類多一個 <code>image_style_guide</code>，版本多一個 <code>image_prompt</code>，兩個都允許 NULL。",
        "風格規範寫「文字怎麼排」與「禁止什麼」，禁止核准文案以外的任何文字。") +
     """
""" +
     warn("<p>已經執行過的 migration 不能修改（Flyway 會檢查 checksum）。要調整風格規範，請在後台編輯，或新增下一支 migration。</p>")),

    ("entity", "Entity 與 DTO 加欄位", code("""// 1. 欄位：放在 brandGuide 下面
    /** 圖片風格規範：產生商品圖 prompt 時使用，讓同品類的圖片風格一致 */
    @Column(name = "image_style_guide", columnDefinition = "TEXT")
    private String imageStyleGuide;

// 2. 建構子與 update 方法：在 brandGuide 後面多一個參數，並記得指定
    public Category(String code, String name, String legalSummary, String brandGuide, String imageStyleGuide,
            boolean enabled) {
        ...
        this.imageStyleGuide = imageStyleGuide;
        ...
    }

// 3. getter
    public String getImageStyleGuide() {
        return imageStyleGuide;
    }""", "java", path="src/main/java/com/example/copycompliance/category/entity/Category.java（修改）") +
     """
""" +
     code("""// CategoryRequest、CategoryResponse：在 brandGuide 後面加一個欄位
        String brandGuide,
        String imageStyleGuide,

// CategoryResponse.from：在 getBrandGuide() 後面加
                category.getBrandGuide(),
                category.getImageStyleGuide(),

// CategoryService 的 create 與 update：把 request.imageStyleGuide() 傳進去
        new Category(request.code(), request.name().trim(), request.legalSummary(),
                request.brandGuide(), request.imageStyleGuide(), request.enabled());
        category.update(request.code(), request.name().trim(), request.legalSummary(), request.brandGuide(),
                request.imageStyleGuide(), request.enabled());""", "java", path="src/main/java/com/example/copycompliance/category/dto/CategoryRequest.java、CategoryResponse.java、service/CategoryService.java（修改）") +
     """
""" +
     code("""// CopyVersion：欄位放在 llmModel 下面
    /** 依這個版本產生的商品圖 prompt；還沒產生時為 null */
    @Column(name = "image_prompt", columnDefinition = "TEXT")
    private String imagePrompt;

    public String getImagePrompt() {
        return imagePrompt;
    }

    /** 存入（或覆蓋）圖片 prompt。不影響文案內容與檢核結果 */
    public void attachImagePrompt(String imagePrompt) {
        this.imagePrompt = imagePrompt;
    }

// VersionContent：在 fullText 後面加 imagePrompt
public record VersionContent(int versionNo, String title, List<String> bullets, String description, String fullText,
        String imagePrompt, LocalDateTime createdAt) {

    public static VersionContent from(CopyVersion v) {
        return new VersionContent(v.getVersionNo(), v.getTitle(), List.copyOf(v.getBullets()), v.getDescription(),
                v.fullText(), v.getImagePrompt(), v.getCreatedAt());
    }
}""", "java", path="src/main/java/com/example/copycompliance/copy/entity/CopyVersion.java、copy/dto/VersionContent.java（修改）") +
     """
""" +
     points(
        "Category 建構子多了一個參數，既有測試裡的 <code>new Category(...)</code>、<code>new CategoryResponse(...)</code> 也要補上（傳 null 或任意字串）。",
        "CopyVersion 只開放 <code>attachImagePrompt</code>，沒有修改標題、賣點、描述的方法。")),

    ("generator", "ImagePromptGenerator", P20.f(f"{J}/copy/dto/GeneratedImagePrompt.java", "java") +
     """
""" +
     P20.f(f"{J}/copy/service/ImagePromptGenerator.java", "java") +
     """
""" +
     points(
        "和 <code>CopyGenerator</code> 一樣分兩步：<code>buildPrompt</code> 在交易內讀資料，<code>generate</code> 在交易外呼叫 LLM。",
        "LLM 輸出一律是 JSON 並驗證（<code>LlmJsonCaller</code> 失敗重試一次）。",
        "<code>compose</code> 把核准的文字接在最後，是「LLM 改不到字」的關鍵；設成 static 方便單獨測試。",
        "畫面描述用英文：多數繪圖模型對英文的理解比較好；要顯示的中文字則明確要求「exactly as written」。")),

    ("api", "Service、API 與匯出", code("""// CopyService：注入 ImagePromptGenerator（欄位、建構子參數、指定）
    private final ImagePromptGenerator imagePromptGenerator;

    public CopyService(..., CopyGenerator copyGenerator, ImagePromptGenerator imagePromptGenerator,
            ComplianceChecker complianceChecker, CopyQueryService queryService, TransactionTemplate tx) {
        ...
        this.imagePromptGenerator = imagePromptGenerator;
        ...
    }

// 新增 import
import com.example.copycompliance.copy.entity.CopyStatus;

    /**
     * 依核准的定稿產生圖文商品圖的圖片 prompt，存在該版本上。
     * 圖片會直接放標題與賣點，所以只有 APPROVED（已檢核且主管核准）才能產生；不改變文案狀態。
     */
    public CopyDetailResponse generateImagePrompt(Long copyId, CurrentUser user) {
        // 1. 交易內：確認已核准，讀定稿與品類，組提示詞
        ImagePromptInput input = tx.execute(status -> {
            Copy copy = findEditable(copyId, user);
            if (copy.getStatus() != CopyStatus.APPROVED) {
                throw new InvalidStateException("文案核准後才能產生圖文 prompt");
            }
            CopyVersion version = currentVersion(copy);
            Product product = copy.getProduct();
            return new ImagePromptInput(version.getId(), version.getVersionNo(),
                    imagePromptGenerator.buildPrompt(product.getCategory(), product.getName(), version.getTitle(),
                            version.getBullets(), version.fullText()));
        });

        // 2. 交易外：呼叫 LLM
        String imagePrompt = imagePromptGenerator.generate(input.prompt());

        // 3. 交易內：存到版本上
        tx.executeWithoutResult(status -> {
            Copy copy = copyRepository.findById(copyId).orElseThrow();
            if (copy.getCurrentVersion() != input.versionNo()) {
                throw new InvalidStateException("產生期間文案已新增版本，請重新產生");
            }
            versionRepository.findById(input.versionId()).orElseThrow().attachImagePrompt(imagePrompt);
        });
        return queryService.detail(copyId, user);
    }

    /** 產生圖片 prompt 需要的資料（在交易內讀好，交易外使用） */
    private record ImagePromptInput(Long versionId, int versionNo, ImagePromptGenerator.Prompt prompt) {
    }""", "java", path="src/main/java/com/example/copycompliance/copy/service/CopyService.java（修改）") +
     """
""" +
     code("""    /** 依核准的定稿產生圖文商品圖的圖片 prompt（僅 APPROVED） */
    @PostMapping("/{id}/image-prompt")
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public CopyDetailResponse imagePrompt(@PathVariable Long id, @AuthenticationPrincipal Jwt jwt) {
        return copyService.generateImagePrompt(id, CurrentUser.from(jwt));
    }""", "java", path="src/main/java/com/example/copycompliance/copy/controller/CopyController.java（加入）") +
     """
""" +
     P20.f(f"{J}/review/service/CopyExporter.java", "java") +
     """
""" +
     points(
        "不是 APPROVED 就丟 <code>InvalidStateException</code>，由 GlobalExceptionHandler 轉成 <code>409 INVALID_STATE</code>。",
        "只檢查狀態、不改狀態，所以沒有呼叫 <code>CopyStatus</code> 的轉換方法。",
        "匯出的 txt、csv 一起帶出圖文 prompt；csv 的賣點欄位改成依實際數量產生（匯入的文案不一定是 3 點）。")),

    ("backend-test", "後端測試", code('    @Test\n    @DisplayName("產生圖文 prompt：核准前回 409；核准後 = LLM 畫面描述＋原封不動的標題與賣點")\n    void imagePrompt() throws Exception {\n        when(llmClient.chat(contains("美術指導"), anyString(), any())).thenReturn("""\n                {"scene": "Cold brew oolong tea on a light wooden table, headline at the top"}""");\n        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.buyer(), productId, "冷泡烏龍", "清爽順口");\n\n        mockMvc.perform(post("/api/v1/copies/" + copyId + "/image-prompt").with(TestUsers.buyer()))\n                .andExpect(status().isConflict())\n                .andExpect(jsonPath("$.code").value("INVALID_STATE"));\n\n        mockMvc.perform(post("/api/v1/copies/" + copyId + "/submit").with(TestUsers.buyer()))\n                .andExpect(status().isOk());\n        mockMvc.perform(post("/api/v1/copies/" + copyId + "/review").with(TestUsers.reviewer())\n                .contentType(MediaType.APPLICATION_JSON).content("{\\"action\\": \\"APPROVE\\"}"))\n                .andExpect(status().isOk());\n\n        mockMvc.perform(post("/api/v1/copies/" + copyId + "/image-prompt").with(TestUsers.buyer()))\n                .andExpect(status().isOk())\n                .andExpect(jsonPath("$.status").value("APPROVED"))\n                .andExpect(jsonPath("$.currentVersion.imagePrompt").value(Matchers.allOf(\n                        Matchers.startsWith("Cold brew oolong tea on a light wooden table"),\n                        Matchers.containsString("Headline: 「冷泡烏龍」"),\n                        Matchers.containsString("Labels: 「清香回甘」 「冷熱皆宜」 「方便攜帶」"))));\n    }\n\n    @Test\n    @DisplayName("產生圖文 prompt：審核主管不能操作")\n    void imagePromptForbiddenForReviewer() throws Exception {\n        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.buyer(), productId, "冷泡烏龍", "清爽順口");\n        mockMvc.perform(post("/api/v1/copies/" + copyId + "/image-prompt").with(TestUsers.reviewer()))\n                .andExpect(status().isForbidden());\n    }', "java", path="src/test/java/com/example/copycompliance/copy/CopyApiTest.java（加入）") +
     """
<p>檔案最上面加 <code>import org.hamcrest.Matchers;</code>。</p>
""" +
     term("./gradlew test") +
     """
""" +
     check("<p>BUILD SUCCESSFUL。測試用 <code>@MockitoBean</code> 換掉 LlmClient：系統提示詞含「美術指導」時回傳假的 scene，不會呼叫真的 LLM。</p>")),

    ("frontend-model", "前端：型別、service 與品類表單", code("""// Category、CategoryRequest：在 brandGuide 下面加
  /** 圖片風格規範：產生商品圖 prompt 時使用 */
  imageStyleGuide: string | null;

// VersionContent：在 fullText 下面加
  imagePrompt: string | null;""", "typescript", path="src/app/core/api/models.ts（修改）") +
     """
""" +
     W20.add(f"{A}/core/api/copy.service.ts", "typescript") +
     """
""" +
     code("""    <mat-form-field appearance="outline" subscriptSizing="dynamic">
      <mat-label>圖片風格規範</mat-label>
      <textarea matInput id="category-image-style" formControlName="imageStyleGuide" rows="4"></textarea>
      <mat-hint>背景、光線、構圖、禁止出現的元素</mat-hint>
    </mat-form-field>""", "xml", path="src/app/features/admin/category-form-dialog/category-form-dialog.component.html（在品牌規範下面加入）") +
     """
""" +
     code("""// form 加一個控制項（放在 brandGuide 下面）
    imageStyleGuide: [this.category?.imageStyleGuide ?? ''],

// save()：空字串轉成 null
    const request: CategoryRequest = {
      ...v,
      legalSummary: v.legalSummary || null,
      brandGuide: v.brandGuide || null,
      imageStyleGuide: v.imageStyleGuide || null,
    };""", "typescript", path="src/app/features/admin/category-form-dialog/category-form-dialog.component.ts（修改）") +
     """
""" +
     points(
        "欄位名稱和後端完全一致（<code>imageStyleGuide</code>、<code>imagePrompt</code>），型別集中在 <code>models.ts</code>。",
        "加了欄位後，測試裡手寫的 Category、VersionContent 物件也要補 <code>imageStyleGuide: null</code>、<code>imagePrompt: null</code>，否則 TypeScript 會報錯。")),

    ("frontend-editor", "前端：文案編輯器的圖文 prompt 區塊", code("""        <!-- 圖文 prompt：核准後用定稿的標題與賣點產生，貼到 AI 繪圖工具一次生出含文字的商品圖 -->
        <section class="image-prompt" aria-labelledby="image-prompt-title">
          <div class="image-prompt-head">
            <h3 id="image-prompt-title">圖文 prompt</h3>
            @if (c.status === 'APPROVED') {
              <button mat-stroked-button type="button" (click)="generateImagePrompt()" [disabled]="busy()">
                {{ c.currentVersion.imagePrompt ? '重新產生' : '產生圖文 prompt' }}
              </button>
            }
          </div>
          @if (c.status !== 'APPROVED') {
            <p class="tip">主管核准後，可以用定稿的標題與賣點產生圖文 prompt。</p>
          } @else {
            @if (c.currentVersion.imagePrompt; as prompt) {
              <p class="prompt-text">{{ prompt }}</p>
              <button mat-button type="button" (click)="copyImagePrompt(prompt)">
                <mat-icon aria-hidden="true">content_copy</mat-icon>
                複製
              </button>
              <p class="tip">生成圖片後請核對圖上的文字：繪圖工具偶爾會寫錯字或多加文字。</p>
            } @else {
              <p class="tip">依定稿與品類的圖片風格規範產生，貼到 AI 繪圖工具就能生出含標題與賣點的商品圖。</p>
            }
          }
        </section>""", "xml", path="src/app/features/copies/copy-editor/copy-editor.component.html（放在左欄 section 的最後）") +
     """
""" +
     W20.add(f"{A}/features/copies/copy-editor/copy-editor.component.ts", "typescript") +
     """
""" +
     code(""".image-prompt {
  margin-top: var(--cc-space-md);
  padding: var(--cc-space-md) var(--cc-space-lg);
  border-radius: var(--mat-sys-corner-large);
  background: var(--mat-sys-surface-container-low);
}

.image-prompt-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--cc-space-sm);

  h3 {
    margin: 0;
  }
}

/* prompt 是要貼給工具的文字，用等寬字體方便核對 */
.prompt-text {
  margin: var(--cc-space-md) 0 var(--cc-space-xs);
  padding: var(--cc-space-md);
  border-radius: var(--mat-sys-corner-medium);
  background: var(--mat-sys-surface-container-lowest);
  font: var(--mat-sys-body-medium);
  font-family: ui-monospace, Consolas, monospace;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

/* 手機：和原文框一樣縮小左右留白（加進原本 @media (max-width: 599px) 的清單） */
@media (max-width: 599px) {
  .image-prompt {
    padding-inline: var(--cc-space-md);
  }
}""", "scss", path="src/app/features/copies/copy-editor/copy-editor.component.scss（加在最後）") +
     """
""" +
     code("""  it('核准前不顯示產生圖文 prompt 按鈕', () => {
    expect(fixture.nativeElement.querySelector('.image-prompt button')).toBeNull();
  });

  it('核准後產生圖文 prompt：呼叫 API 並顯示結果', () => {
    fixture.componentInstance.copy.set({ ...detail, status: 'APPROVED' });
    const withPrompt = {
      ...detail,
      status: 'APPROVED' as const,
      currentVersion: { ...detail.currentVersion, imagePrompt: 'Oolong tea, soft light' },
    };
    copySpy.generateImagePrompt.and.returnValue(of(withPrompt));

    fixture.componentInstance.generateImagePrompt();
    fixture.detectChanges();

    expect(copySpy.generateImagePrompt).toHaveBeenCalledWith(7);
    expect(fixture.nativeElement.querySelector('.prompt-text').textContent).toContain('Oolong tea, soft light');
  });""", "typescript", path="src/app/features/copies/copy-editor/copy-editor.component.spec.ts（加入）") +
     """
<p>spec 的 <code>createSpyObj</code> 清單也要加上 <code>'generateImagePrompt'</code>。</p>
""" +
     points(
        "核准前只顯示說明，不顯示按鈕；真正擋住的是後端的 409。",
        "區塊放在左欄「原文」卡片裡，標題用 <code>&lt;h3&gt;</code>（卡片的標題是 <code>&lt;h2&gt;</code>），標題層級才連貫；樣式沿用第 2 章的間距與色彩變數，深色模式也正常。",
        "<code>@if (...; as prompt)</code> 只能寫在第一個 <code>@if</code>，不能寫在 <code>@else if</code>，所以這裡用巢狀的 <code>@if</code>。") +
     """
""" +
     trouble(""""as" expression is only allowed on the primary @if block""", "<p>把 <code>@else if (x; as y)</code> 改成 <code>@else { @if (x; as y) { ... } }</code>。</p>")),

    ("run", "試試看", term("""./gradlew bootRun      # 後端（會執行 V15）
npm start              # 前端""") +
     """
<ol class="plain">
<li>admin 登入 → 品類維護 → 編輯「食品」，看到「圖片風格規範」已有預設內容。</li>
<li>buyer 匯入一篇合規文案並送審；reviewer 核准。</li>
<li>buyer 打開文案 → 左欄下方按「產生圖文 prompt」→ 出現英文畫面描述，最後是原封不動的標題與賣點。</li>
<li>按「複製」，貼到網頁版繪圖工具（例如 Gemini、ChatGPT、Ideogram）生圖。</li>
<li>核對圖上的字有沒有錯字或多出來的字。</li>
</ol>
""" +
     check("<p>未核准的文案看不到按鈕；核准後可以產生，匯出的 txt、csv 也有圖文 prompt。</p>") +
     """
""" +
     warn("<p>繪圖工具寫中文不一定準：偶爾會寫錯字、漏字或自己多加字。圖片上架前一定要人工核對，這張圖沒有經過系統檢核。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/image-prompt
git add .
git commit -m "feat: 核准後產生圖文 prompt"
git push -u origin feature/image-prompt""") +
     """
<p>前後端兩個 repo 都要各自提交。</p>"""),

]


# ───────────────────────── 第 21 章 延伸：商品圖檢核 ─────────────────────────
CH21_GOAL = ("""<p class="lead">文案版本可以附一張商品圖。檢核時由看得懂圖片的 LLM 讀出圖上文字（再用同一套規則檢核），並依品類的圖片檢核規範找出違規畫面元素；圖片有高風險一樣不能送審。</p><div class="meta"><span><b>預計時間</b> 4 小時</span><span><b>對應 SPEC</b> 後端 4、5.1、5.3、7.2、7.3；前端 4.4、4.6、4.7</span></div>""")

CH21 = [
    ("design", "設計：圖片要檢查什麼", """<p>電商的商品圖常常直接把宣稱寫在圖上（「三高族群首選」），或放醫師、藥丸這類暗示療效的畫面。只檢核文字，這些都會漏掉。本章讓文案版本可以附一張商品圖，檢核時一併檢查。</p>
<div class="table-wrap"><table>
<tr><th>要檢查的</th><th>做法</th></tr>
<tr><td>圖上的文字</td><td>看得懂圖片的 LLM（vision model）把字讀出來，再用<strong>同一套</strong>規則比對＋語意判斷檢核</td></tr>
<tr><td>違規的畫面元素</td><td>LLM 依品類的「圖片檢核規範」判斷（例如醫療意象、身材前後對比）</td></tr>
</table></div>
""" +
     code("""上傳商品圖 ──► 新版本（文字不變、換上新圖片）──► 自動檢核
                                                │
     文案文字 ── 規則比對＋語意判斷 ───────────────┤ source = TEXT
                                                │
     商品圖 ── vision LLM ─┬─ 圖上文字 ── 規則比對＋語意判斷 ─┤ source = IMAGE_TEXT
                           └─ 違規畫面元素 ─────────────────┘ source = IMAGE_ELEMENT
                                                │
                              有任一筆 HIGH（含圖片）就不能送審""", "plaintext", tag="流程") +
     """
<div class="table-wrap"><table>
<tr><th>設計決定</th><th>原因</th></tr>
<tr><td>圖片掛在<strong>文案版本</strong>上，換圖＝新版本</td><td>符合「文案不可覆寫」；主管看到的是同一版的文字與圖片</td></tr>
<tr><td>圖片另存一張表 <code>copy_images</code>，版本只記 <code>image_id</code></td><td>改文字產生新版本時沿用同一張圖，不用複製幾 MB 的資料</td></tr>
<tr><td>檢核結果多一個 <code>source</code></td><td>前端要分辨：文案的結果可以標色、改字；圖片的結果只能換圖</td></tr>
<tr><td>讀出的圖上文字存在版本的 <code>image_text</code></td><td>圖上文字的結果位置（start、end）指向這份文字，前端才能標色</td></tr>
<tr><td>圖片檢核規範是品類的資料</td><td>品類通用：程式裡不寫死「醫師」「藥丸」</td></tr>
</table></div>
""" +
     points(
        "Groq 看得懂圖片的模型是 <code>qwen/qwen3.8-27b</code>（Preview，一次最多 3 張、單張 20 MB），用 OpenAI 相容的格式傳圖：把圖片轉成 base64 的 data URL。",
        """Preview 模型可能被更換，以 <code>curl https://api.groq.com/openai/v1/models -H "Authorization: Bearer &lt;key&gt;"</code> 列出的清單為準。""") +
     """
""" +
     warn("<p>商品圖會送給外部的 LLM：只上傳商品圖，不要上傳有人臉、姓名、電話等個資的圖片。</p>")),

    ("migration", "資料表：Flyway migration", P21.f("src/main/resources/db/migration/V16__copy_images.sql", "sql") +
     """
""" +
     points(
        "<code>LONGBLOB</code> 是 MySQL 存大型二進位資料的型別（最大 4 GB）；我們在程式裡限制 5 MB。",
        "<code>source</code> 用 <code>DEFAULT 'TEXT'</code>：舊的檢核結果都是文案文字，不用另外補資料。",
        "圖片檢核規範每行一項「畫面元素｜風險等級｜條文依據｜理由」，原樣交給 LLM 參考。") +
     """
""" +
     warn("<p>已經執行過的 migration 不能修改。要調整圖片檢核規範，請在後台「品類」表單編輯。</p>")),

    ("entity", "Entity 與 DTO", P21.f(f"{J}/compliance/entity/FindingSource.java", "java") +
     """
""" +
     P21.f(f"{J}/copy/entity/CopyImage.java", "java") +
     """
""" +
     P21.f(f"{J}/copy/repository/CopyImageRepository.java", "java") +
     """
""" +
     code("""// 1. 欄位：放在 ruleId 下面
    /** 結果出自文案文字、圖上文字或圖片畫面元素 */
    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private FindingSource source;

// 2. 建構子多一個參數
    public ComplianceFinding(CopyVersion copyVersion, FindingSource source, Detection d) {
        this.copyVersion = copyVersion;
        this.source = source;
        ...
    }

// 3. getter
    public FindingSource getSource() {
        return source;
    }""", "java", path="src/main/java/com/example/copycompliance/compliance/entity/ComplianceFinding.java（修改）") +
     """
""" +
     code("""// 1. 欄位：放在 imagePrompt 下面
    /** 這個版本附的商品圖（copy_images.id）；沒有圖片為 null */
    @Column(name = "image_id")
    private Long imageId;

    /** 檢核時從商品圖讀出的文字；圖上文字的檢核結果位置指向這份文字 */
    @Column(name = "image_text", columnDefinition = "TEXT")
    private String imageText;

// 2. 建構子最後多一個參數 imageId，並記得指定
    public CopyVersion(Copy copy, int versionNo, String title, List<String> bullets, String description,
            Long templateId, String llmModel, Long imageId) {
        ...
        this.imageId = imageId;
    }

// 3. 方法
    public Long getImageId() {
        return imageId;
    }

    public boolean hasImage() {
        return imageId != null;
    }

    public String getImageText() {
        return imageText;
    }

    /** 存入（或覆蓋）檢核時讀出的圖上文字 */
    public void attachImageText(String imageText) {
        this.imageText = imageText;
    }""", "java", path="src/main/java/com/example/copycompliance/copy/entity/CopyVersion.java（修改）") +
     """
""" +
     code("""// Category：欄位放在 imageStyleGuide 下面；建構子與 update 在 imageStyleGuide 後面多一個參數；加 getter
    /** 圖片檢核規範：禁止出現的畫面元素，檢核商品圖時給 LLM 參考；null 時只檢核圖上文字 */
    @Column(name = "image_check_guide", columnDefinition = "TEXT")
    private String imageCheckGuide;

    public String getImageCheckGuide() {
        return imageCheckGuide;
    }

// CategoryRequest、CategoryResponse：在 imageStyleGuide 後面加 String imageCheckGuide
// CategoryResponse.from：在 getImageStyleGuide() 後面加 category.getImageCheckGuide()
// CategoryService 的 create 與 update：在 request.imageStyleGuide() 後面加 request.imageCheckGuide()""", "java", path="src/main/java/com/example/copycompliance/category/…（修改）") +
     """
""" +
     P21.f(f"{J}/copy/dto/VersionContent.java", "java") +
     """
""" +
     P21.f(f"{J}/copy/dto/FindingResponse.java", "java") +
     """
""" +
     P21.f(f"{J}/copy/dto/ImageFile.java", "java") +
     """
""" +
     points(
        """<code>@Lob</code> 告訴 Hibernate 這是大型資料；搭配 <code>columnDefinition = "LONGBLOB"</code>，啟動時的欄位檢查（<code>ddl-auto: validate</code>）才會通過。""",
        "CopyVersion 存的是 <code>Long imageId</code>，和 <code>templateId</code> 一樣，不用 <code>@ManyToOne</code>：查版本時完全不會碰到圖片資料。",
        "建構子多了參數，既有測試裡的 <code>new Category(...)</code>、<code>new CategoryResponse(...)</code> 也要補上。")),

    ("llm", "讓 LlmClient 可以帶圖片", P21.f(f"{J}/llm/LlmImage.java", "java") +
     """
""" +
     P21.add(f"{J}/llm/LlmClient.java", "java") +
     """
""" +
     code("""    @Override
    public String chat(String systemPrompt, String userPrompt, LlmOptions options) {
        return send(properties.model(), systemPrompt, userPrompt, options);
    }

    /**
     * user 訊息的 content 改成陣列：一段文字＋一張圖片（data URL）。
     * 這是 OpenAI 相容 API 傳圖片的格式，Groq 等服務都支援。
     */
    @Override
    public String chatWithImage(String systemPrompt, String userPrompt, LlmImage image, LlmOptions options) {
        if (properties.visionModel() == null || properties.visionModel().isBlank()) {
            throw new LlmBadResponseException("尚未設定 LLM_VISION_MODEL，無法檢核圖片");
        }
        List<Map<String, Object>> content = List.of(
                Map.of("type", "text", "text", userPrompt),
                Map.of("type", "image_url", "image_url", Map.of("url", image.toDataUrl())));
        return send(properties.visionModel(), systemPrompt, content, options);
    }

    /** userContent 是文字（String）或「文字＋圖片」的陣列 */
    private String send(String model, String systemPrompt, Object userContent, LlmOptions options) {
        if (properties.baseUrl() == null || properties.baseUrl().isBlank()) {
            throw new LlmBadResponseException("尚未設定 LLM_BASE_URL，無法呼叫 AI 服務");
        }
        Map<String, Object> body = Map.of(
                "model", model,
                "temperature", options.temperature(),
                "messages", List.of(
                        Map.of("role", "system", "content", systemPrompt),
                        Map.of("role", "user", "content", userContent)));
        try {
            ...（以下和原本相同）""", "java", path="src/main/java/com/example/copycompliance/llm/OpenAiCompatibleLlmClient.java（修改：chat 改成呼叫共用的 send）") +
     """
""" +
     code("""    public <T> T call(String systemPrompt, String userPrompt, LlmOptions options, Class<T> type, Predicate<T> isValid) {
        return call(systemPrompt, userPrompt, null, options, type, isValid);
    }

    /** 同上，但附一張圖片給模型看；image 為 null 時就是一般的文字呼叫 */
    public <T> T call(String systemPrompt, String userPrompt, LlmImage image, LlmOptions options, Class<T> type,
            Predicate<T> isValid) {
        for (int attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
            String reply = image == null
                    ? llmClient.chat(systemPrompt, userPrompt, options)
                    : llmClient.chatWithImage(systemPrompt, userPrompt, image, options);
            try {
            ...（以下和原本相同）""", "java", path="src/main/java/com/example/copycompliance/llm/LlmJsonCaller.java（修改）") +
     """
""" +
     code("""// LlmProperties：最後多一個 visionModel
public record LlmProperties(String baseUrl, String apiKey, String model, int timeoutSeconds, String visionModel) {
}""", "java", path="src/main/java/com/example/copycompliance/llm/LlmProperties.java（修改）") +
     """
""" +
     code("""spring:
  servlet:
    multipart:
      # 商品圖上限 5 MB（SPEC 4 copy_images），請求本身多留一點給其他欄位
      max-file-size: 5MB
      max-request-size: 6MB

app:
  llm:
    model: ${LLM_MODEL:}
    # 看得懂圖片的模型，檢核商品圖用（Groq：qwen/qwen3.8-27b）。沒設定時有附圖的文案無法檢核
    vision-model: ${LLM_VISION_MODEL:}""", "yaml", path="src/main/resources/application.yml（加入）") +
     """
""" +
     code("""# .env（和 .env.example 都要加）
LLM_VISION_MODEL=qwen/qwen3.8-27b""", "bash", path=".env") +
     """
""" +
     code("""# src/test/resources/application.yml 的 app.llm 底下
    vision-model: test-vision-model""", "yaml", path="src/test/resources/application.yml（加入）") +
     """
""" +
     points(
        "傳圖片時 user 訊息的 <code>content</code> 從字串變成陣列：一段 <code>text</code>＋一張 <code>image_url</code>。",
        "看圖要用另一個模型，所以多一個設定 <code>vision-model</code>；文字的生成與檢核照舊用 <code>model</code>。",
        "Service 還是只依賴 <code>LlmClient</code> 介面，測試照樣用 <code>@MockitoBean</code> 換掉。")),

    ("checker", "ImageChecker 與圖片格式判斷", P21.f(f"{J}/compliance/service/ImageChecker.java", "java") +
     """
""" +
     P21.f(f"{J}/copy/service/ImageFiles.java", "java") +
     """
""" +
     points(
        "一次 LLM 呼叫同時拿到「圖上文字」與「畫面元素」，比呼叫兩次省時間與額度。",
        "畫面元素沒有位置，<code>start</code>、<code>end</code> 固定為 0。",
        "和 SemanticChecker 一樣驗證每一筆：等級不合法或欄位不完整就丟掉，不存未驗證的內容。",
        "不相信檔名與瀏覽器送來的 Content-Type，而是看檔案開頭的幾個位元組（magic number）判斷格式。")),

    ("service", "Service、API 與錯誤處理", code("""// CopyService：多注入 CopyImageRepository 與 ImageChecker（欄位、建構子參數、指定）
    private final CopyImageRepository imageRepository;
    private final ImageChecker imageChecker;

// createCopy 建立第 1 版時沒有圖片：最後一個參數傳 null
        versionRepository.save(new CopyVersion(copy, 1, title, bullets, description, templateId, llmModel, null));

    /** 新增版本（不覆寫舊版本），狀態回到 DRAFT，再自動檢核。上一版有附圖時沿用同一張圖 */
    public CopyDetailResponse addVersion(Long copyId, CopyContentRequest r, CurrentUser user) {
        tx.executeWithoutResult(status -> {
            Copy copy = findEditable(copyId, user);
            Long imageId = currentVersion(copy).getImageId();
            int versionNo = copy.startNewVersion();
            versionRepository.save(new CopyVersion(copy, versionNo, r.title().trim(),
                    r.bullets().stream().map(String::trim).toList(), r.description().trim(), null, null, imageId));
        });
        return check(copyId, user);
    }

    /**
     * 上傳商品圖：文字不變、換上新圖片，建立新版本再自動檢核（SPEC 7.2）。
     * 只收 JPEG、PNG、WebP，格式由檔案內容判斷。
     */
    public CopyDetailResponse uploadImage(Long copyId, byte[] data, CurrentUser user) {
        String contentType = ImageFiles.detectContentType(data);
        if (contentType == null) {
            throw new ValidationException("file", "只接受 JPEG、PNG、WebP 圖片");
        }
        if (data.length > ImageFiles.MAX_BYTES) {
            throw new ValidationException("file", "圖片不可超過 5 MB");
        }
        tx.executeWithoutResult(status -> {
            Copy copy = findEditable(copyId, user);
            CopyVersion current = currentVersion(copy);
            int versionNo = copy.startNewVersion(); // 狀態不能新增版本時（例如送審中）會丟 409，圖片也不會存
            CopyImage image = imageRepository.save(new CopyImage(copy, contentType, data));
            versionRepository.save(sameText(copy, current, versionNo, image.getId()));
        });
        return check(copyId, user);
    }

    /** 移除商品圖：建立沒有圖片的新版本再自動檢核。目前版本沒有圖片時 409 */
    public CopyDetailResponse removeImage(Long copyId, CurrentUser user) {
        tx.executeWithoutResult(status -> {
            Copy copy = findEditable(copyId, user);
            CopyVersion current = currentVersion(copy);
            if (!current.hasImage()) {
                throw new InvalidStateException("目前版本沒有圖片");
            }
            int versionNo = copy.startNewVersion();
            versionRepository.save(sameText(copy, current, versionNo, null));
        });
        return check(copyId, user);
    }

    /** 檢核最新版本：DRAFT → CHECKED */
    public CopyDetailResponse check(Long copyId, CurrentUser user) {
        // 1. 交易內：確認狀態，讀出全文、品類與規則
        CheckInput input = tx.execute(status -> {
            Copy copy = findEditable(copyId, user);
            copy.getStatus().check(); // 只先確認「現在可以檢核」，狀態最後才真正改變
            CopyVersion version = currentVersion(copy);
            Category category = copy.getProduct().getCategory();
            List<ComplianceRule> rules = ruleRepository.findByCategoryIdAndEnabledTrue(category.getId());
            LlmImage image = null;
            if (version.hasImage()) {
                CopyImage copyImage = imageRepository.findById(version.getImageId()).orElseThrow();
                image = new LlmImage(copyImage.getContent(), copyImage.getContentType());
            }
            return new CheckInput(version.getId(), version.getVersionNo(), version.fullText(), category.getName(),
                    category.getLegalSummary(), rules, image, category.getImageCheckGuide());
        });

        // 2. 交易外：規則比對＋語意判斷（LLM）
        List<Detection> detections = complianceChecker.check(input.fullText(), input.categoryName(),
                input.legalSummary(), input.rules());

        // 2b. 交易外：有附圖時，讀出圖上文字並用同一套規則檢核，再找違規畫面元素（SPEC 5.1 第 8 步）
        ImageCheck imageCheck = input.image() == null ? null : checkImage(input);

        // 3. 交易內：存結果、改狀態
        tx.executeWithoutResult(status -> {
            Copy copy = copyRepository.findById(copyId).orElseThrow();
            if (copy.getCurrentVersion() != input.versionNo()) {
                throw new InvalidStateException("檢核期間文案已新增版本，請重新檢核");
            }
            CopyVersion version = versionRepository.findById(input.versionId()).orElseThrow();
            findingRepository.deleteByCopyVersionId(input.versionId());
            saveFindings(version, FindingSource.TEXT, detections);
            if (imageCheck == null) {
                version.attachImageText(null);
            } else {
                version.attachImageText(imageCheck.text());
                saveFindings(version, FindingSource.IMAGE_TEXT, imageCheck.textDetections());
                saveFindings(version, FindingSource.IMAGE_ELEMENT, imageCheck.elements());
            }
            copy.markChecked();
        });
        return queryService.detail(copyId, user);
    }

    /** 檢核商品圖：LLM 讀出圖上文字＋畫面元素，圖上文字再跑一次規則比對＋語意判斷 */
    private ImageCheck checkImage(CheckInput input) {
        ImageChecker.Result result = imageChecker.check(input.image(), input.categoryName(), input.imageCheckGuide());
        List<Detection> textDetections = List.of();
        if (!result.text().isEmpty()) {
            textDetections = complianceChecker.check(result.text(), input.categoryName(), input.legalSummary(),
                    input.rules());
        }
        return new ImageCheck(result.text(), textDetections, result.elements());
    }

    private void saveFindings(CopyVersion version, FindingSource source, List<Detection> detections) {
        for (Detection detection : detections) {
            findingRepository.save(new ComplianceFinding(version, source, detection));
        }
    }

    /** 檢核需要的資料（在交易內讀好，交易外使用）。image 在版本沒有附圖時為 null */
    private record CheckInput(Long versionId, int versionNo, String fullText, String categoryName,
            String legalSummary, List<ComplianceRule> rules, LlmImage image, String imageCheckGuide) {
    }

    /** 商品圖的檢核結果：圖上文字、圖上文字命中的詞句、違規畫面元素 */
    private record ImageCheck(String text, List<Detection> textDetections, List<Detection> elements) {
    }

    /** 文字和 from 一樣、圖片換成 imageId 的新版本（上傳、移除圖片用） */
    private CopyVersion sameText(Copy copy, CopyVersion from, int versionNo, Long imageId) {
        return new CopyVersion(copy, versionNo, from.getTitle(), from.getBullets(), from.getDescription(), null, null,
                imageId);
    }""", "java", path="src/main/java/com/example/copycompliance/copy/service/CopyService.java（修改）") +
     """
""" +
     code("""    /** 某個版本附的商品圖；可見範圍和文案詳情相同 */
    public ImageFile image(Long copyId, int versionNo, CurrentUser user) {
        findViewable(copyId, user);
        CopyVersion version = versionRepository.findByCopyIdAndVersionNo(copyId, versionNo)
                .orElseThrow(() -> new NotFoundException("找不到文案版本"));
        if (!version.hasImage()) {
            throw new NotFoundException("這個版本沒有圖片");
        }
        CopyImage image = imageRepository.findById(version.getImageId()).orElseThrow();
        return new ImageFile(image.getContentType(), image.getContent());
    }""", "java", path="src/main/java/com/example/copycompliance/copy/service/CopyQueryService.java（加入，並注入 CopyImageRepository）") +
     """
""" +
     code("""    /** 上傳商品圖（multipart/form-data，欄位名稱 file）：建立有新圖片的版本並自動檢核 */
    @PostMapping(value = "/{id}/image", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @ResponseStatus(HttpStatus.CREATED)
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public CopyDetailResponse uploadImage(@PathVariable Long id, @RequestPart("file") MultipartFile file,
            @AuthenticationPrincipal Jwt jwt) throws IOException {
        return copyService.uploadImage(id, file.getBytes(), CurrentUser.from(jwt));
    }

    /** 移除商品圖：建立沒有圖片的版本並自動檢核 */
    @DeleteMapping("/{id}/image")
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public CopyDetailResponse removeImage(@PathVariable Long id, @AuthenticationPrincipal Jwt jwt) {
        return copyService.removeImage(id, CurrentUser.from(jwt));
    }

    /**
     * 取得某個版本的商品圖，直接回傳圖片本體。
     * 圖片建立後不會再改，瀏覽器可以快取；private 表示只存在使用者自己的瀏覽器
     */
    @GetMapping("/{id}/versions/{versionNo}/image")
    public ResponseEntity<byte[]> image(@PathVariable Long id, @PathVariable int versionNo,
            @AuthenticationPrincipal Jwt jwt) {
        ImageFile image = queryService.image(id, versionNo, CurrentUser.from(jwt));
        return ResponseEntity.ok()
                .contentType(MediaType.parseMediaType(image.contentType()))
                .cacheControl(CacheControl.maxAge(Duration.ofHours(1)).cachePrivate())
                .body(image.content());
    }""", "java", path="src/main/java/com/example/copycompliance/copy/controller/CopyController.java（加入）") +
     """
""" +
     code("""    /** multipart 少了 file 欄位，或內容不是 multipart */
    @ExceptionHandler({ MissingServletRequestPartException.class, MultipartException.class })
    public ResponseEntity<ErrorResponse> handleMultipart(Exception ex) {
        if (ex instanceof MaxUploadSizeExceededException) {
            return badRequest("檔案太大，圖片不可超過 5 MB", Map.of("file", "圖片不可超過 5 MB"));
        }
        return badRequest("請選擇要上傳的檔案", Map.of("file", "請選擇要上傳的檔案"));
    }""", "java", path="src/main/java/com/example/copycompliance/common/exception/GlobalExceptionHandler.java（加入）") +
     """
""" +
     points(
        "上傳、移除圖片和「新增版本」一樣：先 <code>startNewVersion()</code>（狀態不對會丟 409），再自動檢核。",
        "<code>addVersion</code> 會沿用上一版的 <code>imageId</code>：改文字不會讓圖片消失。",
        "呼叫 vision LLM 在交易外進行（和語意判斷一樣），不佔用資料庫連線。",
        "送審不用改：<code>ReviewService.submit</code> 本來就檢查該版本<strong>所有</strong>結果有沒有 HIGH，圖片的結果自然也算進去。",
        "取得圖片的 API 直接回傳圖片本體，<code>Content-Type</code> 用存檔時判斷的格式。")),

    ("backend-test", "後端測試", P21.f(f"{T}/copy/ImageFilesTest.java", "java") +
     """
""" +
     P21.f(f"{T}/compliance/service/ImageCheckerTest.java", "java") +
     """
""" +
     code('    @Test\n    @DisplayName("帶圖片呼叫：改用 vision model，user 訊息是「文字＋圖片 data URL」")\n    void chatWithImage() {\n        server.expect(requestTo("https://llm.example.com/v1/chat/completions"))\n                .andExpect(jsonPath("$.model").value("vision-model"))\n                .andExpect(jsonPath("$.messages[1].content[0].type").value("text"))\n                .andExpect(jsonPath("$.messages[1].content[0].text").value("u"))\n                .andExpect(jsonPath("$.messages[1].content[1].type").value("image_url"))\n                .andExpect(jsonPath("$.messages[1].content[1].image_url.url").value("data:image/png;base64,AQID"))\n                .andRespond(withSuccess("""\n                        {"choices":[{"message":{"content":"{}"}}]}\n                        """, MediaType.APPLICATION_JSON));\n\n        LlmImage image = new LlmImage(new byte[] { 1, 2, 3 }, "image/png");\n        assertThat(client.chatWithImage("s", "u", image, LlmOptions.forCheck())).isEqualTo("{}");\n    }\n\n    @Test\n    @DisplayName("沒設定 vision model 時不呼叫服務，直接丟 LlmBadResponseException")\n    void chatWithImageWithoutVisionModel() {\n        OpenAiCompatibleLlmClient noVision = new OpenAiCompatibleLlmClient(builder.build(),\n                new LlmProperties("https://llm.example.com/v1", "key-123", "free-model", 30, ""));\n\n        assertThatThrownBy(() -> noVision.chatWithImage("s", "u", new LlmImage(new byte[] { 1 }, "image/png"),\n                LlmOptions.forCheck())).isInstanceOf(LlmBadResponseException.class)\n                .hasMessageContaining("LLM_VISION_MODEL");\n    }', "java", path="""src/test/java/com/example/copycompliance/llm/OpenAiCompatibleLlmClientTest.java（加入；LlmProperties 建構子補上 "vision-model"）""") +
     """
""" +
     code('    /** 假的 PNG：只要開頭是 PNG 的 8 個位元組，後端就認得是 PNG（內容不重要，LLM 是 mock） */\n    private static final byte[] PNG = { (byte) 0x89, \'P\', \'N\', \'G\', 0x0D, 0x0A, 0x1A, 0x0A, 1, 2, 3 };\n\n    private static MockMultipartFile png() {\n        return new MockMultipartFile("file", "tea.png", "image/png", PNG);\n    }\n\n    @Test\n    @DisplayName("上傳商品圖：建立新版本並檢核圖上文字與畫面元素，圖片有 HIGH 也不能送審")\n    void uploadImage() throws Exception {\n        when(llmClient.chatWithImage(contains("圖片審查員"), anyString(), any(), any())).thenReturn("""\n                {"text": "三高族群首選\\\\n冷泡烏龍",\n                 "elements": [{"element": "穿白袍的醫師拿著商品", "riskLevel": "HIGH", "legalBasis": "食安法第 28 條第 2 項",\n                               "reason": "醫療意象", "suggestion": "換成一般人飲用的情境"}]}""");\n        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.buyer(), productId, "冷泡烏龍", "清爽順口");\n\n        mockMvc.perform(multipart("/api/v1/copies/" + copyId + "/image").file(png()).with(TestUsers.buyer()))\n                .andExpect(status().isCreated())\n                .andExpect(jsonPath("$.status").value("CHECKED"))\n                .andExpect(jsonPath("$.currentVersion.versionNo").value(2))\n                .andExpect(jsonPath("$.currentVersion.title").value("冷泡烏龍"))\n                .andExpect(jsonPath("$.currentVersion.hasImage").value(true))\n                .andExpect(jsonPath("$.currentVersion.imageText").value("三高族群首選\\n冷泡烏龍"))\n                .andExpect(jsonPath("$.check.summary.high").value(2))\n                .andExpect(jsonPath("$.check.submittable").value(false))\n                .andExpect(jsonPath("$.check.findings[?(@.source == \'IMAGE_TEXT\')].matchedText")\n                        .value(Matchers.contains("三高族群")))\n                .andExpect(jsonPath("$.check.findings[?(@.source == \'IMAGE_TEXT\')].start").value(Matchers.contains(0)))\n                .andExpect(jsonPath("$.check.findings[?(@.source == \'IMAGE_ELEMENT\')].matchedText")\n                        .value(Matchers.contains("穿白袍的醫師拿著商品")));\n\n        // 圖片本體：原封不動傳回來，Content-Type 是後端判斷的格式\n        mockMvc.perform(get("/api/v1/copies/" + copyId + "/versions/2/image").with(TestUsers.buyer()))\n                .andExpect(status().isOk())\n                .andExpect(header().string("Content-Type", "image/png"))\n                .andExpect(content().bytes(PNG));\n        mockMvc.perform(get("/api/v1/copies/" + copyId + "/versions/1/image").with(TestUsers.buyer()))\n                .andExpect(status().isNotFound());\n\n        // 送審被擋\n        mockMvc.perform(post("/api/v1/copies/" + copyId + "/submit").with(TestUsers.buyer()))\n                .andExpect(status().isUnprocessableContent())\n                .andExpect(jsonPath("$.code").value("HIGH_RISK_EXISTS"));\n    }\n\n    @Test\n    @DisplayName("改文字時沿用上一版的圖片；移除圖片後圖片的檢核結果消失，可以送審")\n    void keepAndRemoveImage() throws Exception {\n        when(llmClient.chatWithImage(contains("圖片審查員"), anyString(), any(), any())).thenReturn("""\n                {"text": "", "elements": [{"element": "體重計", "riskLevel": "HIGH", "legalBasis": "準則第 4 條", "reason": "暗示減重"}]}""");\n        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.buyer(), productId, "冷泡烏龍", "清爽順口");\n        mockMvc.perform(multipart("/api/v1/copies/" + copyId + "/image").file(png()).with(TestUsers.buyer()))\n                .andExpect(status().isCreated());\n\n        mockMvc.perform(post("/api/v1/copies/" + copyId + "/versions").with(TestUsers.buyer())\n                .contentType(MediaType.APPLICATION_JSON)\n                .content("""\n                        {"title": "冷泡烏龍 新版", "bullets": ["清香回甘", "冷熱皆宜", "方便攜帶"], "description": "清爽順口"}"""))\n                .andExpect(status().isCreated())\n                .andExpect(jsonPath("$.currentVersion.versionNo").value(3))\n                .andExpect(jsonPath("$.currentVersion.hasImage").value(true))\n                .andExpect(jsonPath("$.currentVersion.imageText").value(""))\n                .andExpect(jsonPath("$.check.findings[?(@.source == \'IMAGE_ELEMENT\')].matchedText")\n                        .value(Matchers.contains("體重計")));\n\n        mockMvc.perform(delete("/api/v1/copies/" + copyId + "/image").with(TestUsers.buyer()))\n                .andExpect(status().isOk())\n                .andExpect(jsonPath("$.currentVersion.versionNo").value(4))\n                .andExpect(jsonPath("$.currentVersion.title").value("冷泡烏龍 新版"))\n                .andExpect(jsonPath("$.currentVersion.hasImage").value(false))\n                .andExpect(jsonPath("$.currentVersion.imageText").doesNotExist())\n                .andExpect(jsonPath("$.check.findings.length()").value(0))\n                .andExpect(jsonPath("$.check.submittable").value(true));\n\n        // 已經沒有圖片了，再移除一次是不合法的狀態\n        mockMvc.perform(delete("/api/v1/copies/" + copyId + "/image").with(TestUsers.buyer()))\n                .andExpect(status().isConflict())\n                .andExpect(jsonPath("$.code").value("INVALID_STATE"));\n    }\n\n    @Test\n    @DisplayName("上傳圖片：不是圖片（只改了副檔名）回 400，不建立新版本")\n    void uploadNotImage() throws Exception {\n        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.buyer(), productId, "冷泡烏龍", "清爽順口");\n        MockMultipartFile fake = new MockMultipartFile("file", "fake.png", "image/png", "<svg></svg>".getBytes());\n\n        mockMvc.perform(multipart("/api/v1/copies/" + copyId + "/image").file(fake).with(TestUsers.buyer()))\n                .andExpect(status().isBadRequest())\n                .andExpect(jsonPath("$.code").value("VALIDATION_ERROR"))\n                .andExpect(jsonPath("$.details.file").exists());\n        mockMvc.perform(get("/api/v1/copies/" + copyId).with(TestUsers.buyer()))\n                .andExpect(jsonPath("$.currentVersion.versionNo").value(1));\n    }\n\n    @Test\n    @DisplayName("上傳圖片：審核主管不能操作")\n    void uploadImageForbiddenForReviewer() throws Exception {\n        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.buyer(), productId, "冷泡烏龍", "清爽順口");\n        mockMvc.perform(multipart("/api/v1/copies/" + copyId + "/image").file(png()).with(TestUsers.reviewer()))\n                .andExpect(status().isForbidden());\n    }', "java", path="src/test/java/com/example/copycompliance/copy/CopyApiTest.java（加入）") +
     """
<p>CopyApiTest 要多 import <code>multipart</code>、<code>delete</code>、<code>content</code>、<code>header</code> 與 <code>MockMultipartFile</code>。</p>
""" +
     term("./gradlew test") +
     """
""" +
     check("<p>BUILD SUCCESSFUL。假的 PNG 只有開頭 8 個位元組是 PNG 格式，因為 LLM 是 mock，內容不重要。</p>") +
     """
""" +
     trouble("測試回 502，log 寫「LLM 回覆不是合法 JSON」", '<p>Java 文字區塊（<code>"""</code>）裡的 <code>\\n</code> 會變成真的換行，放在 JSON 字串中是不合法的。假回覆裡要寫 <code>\\\\n</code>，JSON 收到的才是 <code>\\n</code>。</p>')),

    ("frontend-model", "前端：型別、service 與品類表單", code("""// Category、CategoryRequest：在 imageStyleGuide 下面加
  /** 圖片檢核規範：禁止出現的畫面元素，每行「元素｜等級｜依據｜理由」；null 時只檢核圖上文字 */
  imageCheckGuide: string | null;

// Finding 上面新增型別，Finding 加 source 欄位
/** 檢核結果出自哪裡：TEXT 文案、IMAGE_TEXT 商品圖上的文字、IMAGE_ELEMENT 商品圖的畫面元素 */
export type FindingSource = 'TEXT' | 'IMAGE_TEXT' | 'IMAGE_ELEMENT';

export interface Finding {
  ...
  riskLevel: RiskLevel;
  source: FindingSource;
  detector: Detector;
  ...
}

// VersionContent：在 imagePrompt 下面加
  hasImage: boolean;
  imageText: string | null;""", "typescript", path="src/app/core/api/models.ts（修改）") +
     """
""" +
     W21.add(f"{A}/core/api/copy.service.ts", "typescript") +
     """
""" +
     W21.f(f"{A}/core/api/copy.service.spec.ts", "typescript") +
     """
""" +
     code("""    <mat-form-field appearance="outline" subscriptSizing="dynamic">
      <mat-label>圖片檢核規範</mat-label>
      <textarea matInput id="category-image-check" formControlName="imageCheckGuide" rows="4"></textarea>
      <mat-hint>每行一條：畫面元素｜風險等級｜條文依據｜理由。例：藥丸、針筒、醫院場景｜HIGH｜食安法第 28 條第 2 項｜以醫療意象暗示醫療效能</mat-hint>
    </mat-form-field>""", "xml", path="src/app/features/admin/category-form-dialog/category-form-dialog.component.html（在圖片風格規範下面加入）") +
     """
""" +
     code("""// form 加一個控制項（放在 imageStyleGuide 下面）
    imageCheckGuide: [this.category?.imageCheckGuide ?? ''],

// save() 的 request：空字串轉成 null
      imageCheckGuide: v.imageCheckGuide || null,""", "typescript", path="src/app/features/admin/category-form-dialog/category-form-dialog.component.ts（修改）") +
     """
""" +
     points(
        "上傳檔案用 <code>FormData</code>，不要自己設定 Content-Type：瀏覽器會自動加上 multipart 的 boundary。",
        "圖片 API 需要 token，不能直接把網址放進 <code>&lt;img src&gt;</code>（瀏覽器不會帶 Authorization header），所以用 HttpClient 下載成 Blob。",
        "加了欄位後，測試裡手寫的 Finding、VersionContent、Category 物件也要補 <code>source: 'TEXT'</code>、<code>hasImage: false</code>、<code>imageText: null</code>、<code>imageCheckGuide: null</code>。")),

    ("frontend-image", "前端：商品圖元件 cc-copy-image", W21.f(f"{A}/shared/copy-image/copy-image.component.ts", "typescript") +
     """
""" +
     WP.f(f"{A}/shared/copy-image/copy-image.component.html", "xml") +
     """
""" +
     WP.f(f"{A}/shared/copy-image/copy-image.component.scss", "scss") +
     """
""" +
     W21.f(f"{A}/shared/copy-image/copy-image.component.spec.ts", "typescript") +
     """
""" +
     points(
        "放在 <code>shared/</code>：文案編輯器與審核頁都會用到。",
        "元件只負責顯示與選檔，真正上傳由父元件呼叫 API（它要用回傳的整份文案更新畫面）。",
        "<code>URL.createObjectURL</code> 產生的 <code>blob:</code> 網址用完要 <code>revokeObjectURL</code>，<code>effect</code> 的 <code>onCleanup</code> 會在版本改變或元件消失時執行。",
        "圖上文字直接重用 <code>cc-highlighted-text</code>：位置指向 <code>imageText</code>，所以只傳 <code>IMAGE_TEXT</code> 的結果。")),

    ("frontend-wire", "前端：接到編輯器、結果清單與審核頁", WP.f(f"{A}/features/copies/finding-list/finding-list.component.ts", "typescript") +
     """
""" +
     WP.f(f"{A}/features/copies/finding-list/finding-list.component.html", "xml") +
     """
""" +
     code(""".source {
  padding: 2px var(--cc-space-sm);
  border-radius: var(--mat-sys-corner-full);
  background: var(--mat-sys-secondary-container);
  color: var(--mat-sys-on-secondary-container);
}

.image-tip {
  display: flex;
  align-items: center;
  gap: var(--cc-space-sm);
  margin: var(--cc-space-sm) 0 0;
  color: var(--mat-sys-on-surface-variant);
}""", "scss", path="src/app/features/copies/finding-list/finding-list.component.scss（加在最後）") +
     """
""" +
     code("""// copy-editor.component.ts
// 1. imports 陣列加入 CopyImageComponent（記得 import）
// 2. findings 下面加兩個 computed：
  /** 文案文字的結果：位置指向 fullText，標色與「修改這裡」只能用這些 */
  readonly textFindings = computed(() => this.findings().filter((f) => f.source === 'TEXT'));
  /** 圖上文字的結果：位置指向 imageText */
  readonly imageTextFindings = computed(() => this.findings().filter((f) => f.source === 'IMAGE_TEXT'));

// 3. 標色檢視與下方的操作說明改用 textFindings（copy-editor.component.html）
          <cc-highlighted-text
            [text]="c.currentVersion.fullText"
            [findings]="textFindings()"
            ...
          @if (textFindings().length > 0) {""", "typescript", path="src/app/features/copies/copy-editor/copy-editor.component.ts（修改）") +
     """
""" +
     code("""  /** 上傳或更換商品圖：後端以目前的文字＋新圖片建立新版本並重新檢核 */
  uploadImage(file: File): void {
    this.run(this.copyService.uploadImage(Number(this.id()), file), '已上傳商品圖並重新檢核');
  }

  removeImage(): void {
    this.run(this.copyService.removeImage(Number(this.id())), '已移除商品圖並重新檢核');
  }""", "typescript", path="src/app/features/copies/copy-editor/copy-editor.component.ts（加入）") +
     """
""" +
     code("""        <!-- 編輯文字時不能換圖：上傳會用「已儲存」的文字建立新版本，表單裡還沒存的修改會不見 -->
        <cc-copy-image
          [copyId]="c.id"
          [version]="c.currentVersion"
          [findings]="imageTextFindings()"
          [activeFindingId]="activeFindingId()"
          [editable]="editable() && !editing()"
          [busy]="busy()"
          (upload)="uploadImage($event)"
          (remove)="removeImage()"
          (findingClick)="selectFinding($event)" />""", "xml", path="src/app/features/copies/copy-editor/copy-editor.component.html（放在標色檢視與「圖文 prompt」之間）") +
     """
""" +
     code("""// review-page.component.ts：imports 加入 CopyImageComponent，findings 下面加
  /** 文案文字的結果（位置指向 fullText）；圖上文字的結果（位置指向 imageText） */
  readonly textFindings = computed(() => this.findings().filter((f) => f.source === 'TEXT'));
  readonly imageTextFindings = computed(() => this.findings().filter((f) => f.source === 'IMAGE_TEXT'));""", "typescript", path="src/app/features/review/review-page/review-page.component.ts（修改）") +
     """
""" +
     code("""      <section class="panel" aria-labelledby="original-title">
        <div class="panel-head">
          <h2 id="original-title">原文</h2>
          @if (c.check; as check) {
            <div class="summary" role="group" aria-label="檢核摘要">
              @if (check.summary.high + check.summary.medium + check.summary.hint === 0) {
                <cc-risk-badge level="PASS" />
              } @else {
                <cc-risk-badge level="HIGH" [count]="check.summary.high" />
                <cc-risk-badge level="MEDIUM" [count]="check.summary.medium" />
                <cc-risk-badge level="HINT" [count]="check.summary.hint" />
              }
            </div>
          }
        </div>
        <div class="text-box">
          <cc-highlighted-text
            [text]="c.currentVersion.fullText"
            [findings]="textFindings()"
            [activeFindingId]="activeFindingId()"
            (findingClick)="selectFinding($event)" />
        </div>
        @if (textFindings().length > 0) {
          <p class="cc-tip legend">
            <mat-icon aria-hidden="true">touch_app</mat-icon>
            <span>標色字句可以點選或用 Tab 鍵移動，會在檢核結果中定位說明。</span>
          </p>
        }
        @if (c.currentVersion.hasImage) {
          <cc-copy-image
            [copyId]="c.id"
            [version]="c.currentVersion"
            [findings]="imageTextFindings()"
            [activeFindingId]="activeFindingId()"
            (findingClick)="selectFinding($event)" />
        }
      </section>""", "xml", path="src/app/features/review/review-page/review-page.component.html（左欄改成）") +
     """
""" +
     code("""  it('附圖時：圖片的結果不標在文案上；清單標示「圖片畫面」，不提供改字按鈕', () => {
    const element: Finding = {
      ...detail.check!.findings[0],
      id: 32,
      matchedText: '穿白袍的醫師',
      start: 0,
      end: 0,
      riskLevel: 'HIGH',
      source: 'IMAGE_ELEMENT',
      detector: 'LLM',
    };
    fixture.componentInstance.copy.set({
      ...detail,
      currentVersion: { ...detail.currentVersion, hasImage: true, imageText: '' },
      check: { ...detail.check!, findings: [element, ...detail.check!.findings] },
    });
    fixture.detectChanges();

    // 文案上只標文案的結果（位置 0～0 的圖片結果不能套到 fullText 上）
    const risks = fixture.nativeElement.querySelectorAll('.text-box cc-highlighted-text .risk');
    expect(Array.from<HTMLElement>(risks).map((r) => r.textContent)).toEqual(['增強免疫力']);

    // 清單：文案的結果在前，圖片的在後；圖片的只有說明，沒有按鈕
    const items = fixture.nativeElement.querySelectorAll('cc-finding-list li');
    expect(items[0].textContent).toContain('增強免疫力');
    expect(items[1].querySelector('.source').textContent).toBe('圖片畫面');
    expect(items[1].querySelector('button')).toBeNull();
    expect(items[1].textContent).toContain('請換一張');
  });

  it('上傳商品圖：呼叫 API 並顯示新版本', () => {
    const file = new File(['png'], 'tea.png', { type: 'image/png' });
    copySpy.uploadImage.and.returnValue(
      of({ ...detail, currentVersion: { ...detail.currentVersion, versionNo: 2, hasImage: true, imageText: '' } }),
    );

    fixture.componentInstance.uploadImage(file);
    fixture.detectChanges();

    expect(copySpy.uploadImage).toHaveBeenCalledWith(7, file);
    expect(fixture.nativeElement.querySelector('cc-copy-image img.preview')).not.toBeNull();
  });

  it('編輯文字時不能換圖（上傳會用已儲存的文字，表單裡的修改會不見）', () => {
    const uploadButton = () =>
      Array.from<HTMLButtonElement>(fixture.nativeElement.querySelectorAll('cc-copy-image button')).find((b) =>
        b.textContent?.includes('上傳商品圖'),
      );
    expect(uploadButton()).toBeDefined();

    fixture.componentInstance.startEdit();
    fixture.detectChanges();
    expect(uploadButton()).toBeUndefined();
  });""", "typescript", path="src/app/features/copies/copy-editor/copy-editor.component.spec.ts（加入）") +
     """
<p>editor spec 的 <code>createSpyObj</code> 清單要加 <code>'uploadImage'</code>、<code>'removeImage'</code>、<code>'image'</code>，並在 beforeEach 讓 <code>image</code> 回傳一個 Blob。</p>
""" +
     points(
        "<strong>最容易漏掉的一步</strong>：文案的標色只能用 <code>source</code> 為 <code>TEXT</code> 的結果。圖片結果的位置不是指向 fullText，混進去會標錯字。",
        "編輯表單打開時不顯示上傳按鈕：上傳會用「已儲存」的文字建立新版本，表單裡還沒存的修改會不見。",
        "圖片的結果不給「採用建議」「修改這裡」，改成提示換圖。") +
     """
""" +
     term("""npm test
npm run build""")),

    ("run", "試試看", term("""# .env 設定 LLM_VISION_MODEL=qwen/qwen3.8-27b
./gradlew bootRun      # 後端（會執行 V16）
npm start              # 前端""") +
     """
<ol class="plain">
<li>準備一張測試圖：上面寫「三高族群首選」，並放一顆藥丸或聽診器的圖示（可以用簡報軟體做，另存成 PNG）。</li>
<li>buyer 匯入一篇合規文案 → 在「商品圖」區塊按「上傳商品圖」。</li>
<li>出現新版本，商品圖下方顯示「圖上文字」，「三高族群」標成高風險。</li>
<li>右欄最下面出現「圖上文字」「圖片畫面」的結果，例如「聽診器」「膠囊」，送審按鈕不能按。</li>
<li>按「移除圖片」→ 又一個新版本，圖片的結果消失，可以送審。</li>
<li>admin 登入 → 品類 → 編輯「食品」，看到「圖片檢核規範」。</li>
</ol>
""" +
     check("<p>實測（qwen/qwen3.8-27b，約 4 秒）：圖上文字一字不差讀出「三高族群首選／冷泡烏龍／清香回甘」；規則抓到「三高族群」（HIGH），畫面元素抓到聽診器與膠囊（HIGH，食安法第 28 條第 2 項）。</p>") +
     """
""" +
     trouble("上傳後回 502「尚未設定 LLM_VISION_MODEL，無法檢核圖片」", "<p>在 .env 設定 <code>LLM_VISION_MODEL</code> 後重新啟動後端。圖片已經存成新版本（狀態 DRAFT），設定好之後按「重新檢核」；不想等也可以按「移除圖片」。</p>") +
     """
""" +
     trouble("上傳回 400「檔案太大」", "<p>單張限制 5 MB。用小畫家或線上工具把圖縮小，或另存成 JPEG。</p>") +
     """
""" +
     trouble("後端啟動失敗：Schema-validation: wrong column type … content", """<p>CopyImage 的 <code>content</code> 要同時有 <code>@Lob</code> 與 <code>columnDefinition = "LONGBLOB"</code>。</p>""") +
     """
""" +
     warn("<p>AI 判斷圖片不是百分之百準：可能漏看小字或誤判。系統結果只是風險提示，上架前仍需人工確認。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/image-check
git add .
git commit -m "feat: 商品圖檢核（圖上文字與畫面元素）"
git push -u origin feature/image-check""") +
     """
<p>前後端兩個 repo 都要各自提交，再分別開 Pull Request 合併到 <code>develop</code>。</p>"""),

]
