# CLAUDE.md

這份文件給 Claude Code 在此 repo 工作時參考。完整規格見 `docs/SPEC.md`，有衝突時以 SPEC.md 為準。

## 專案概要

商品文案生成＋法規檢核系統的後端。Spring Boot 4.2、Java 21、Gradle（Groovy DSL）、MySQL 8。前端在另一個 repo `copy-compliance-web`（Angular 19），兩邊以 `docs/SPEC.md` 的 API 規格為契約。

Spring Boot 4 與網路上多數 3.x 範例不同，產生程式碼時注意：

- JSON 預設使用 Jackson 3，套件是 `tools.jackson`，不是 `com.fasterxml.jackson`（註解類別如 `@JsonProperty` 仍在 `com.fasterxml.jackson.annotation`）。
- 不要照抄 3.x 的設定寫法；不確定時以 Spring Boot 4.2 官方文件為準。
- 新增第三方套件前，確認該版本支援 Spring Boot 4（例如 springdoc-openapi 要用 3.x）。

這是教學專題，開發者是程式經驗有限的學生。寫程式時優先選擇清楚易讀的寫法，不要為了精簡使用過於進階的技巧；新增檔案或修改架構時，用中文簡短說明原因。

## 常用指令

```bash
./gradlew bootRun          # 啟動（需先設定 .env）
./gradlew test             # 跑全部測試
./gradlew test --tests '*ComplianceEngine*'   # 跑單一類別的測試
./gradlew build            # 編譯＋測試＋打包
```

## 架構原則（必須遵守）

1. **品類通用**：品類、法規規則、白名單、文案模板、法規摘要都是資料庫裡的資料。**禁止**在程式碼中寫死任何品類或法規詞句（例如 `if (category == FOOD)`、`List.of("降血壓")`）。新增品類應該只需要新增資料。
2. **LLM 只能經過 `LlmClient`**：所有模型呼叫都透過 `llm` 套件的 `LlmClient` 介面。不要在 service 裡直接用 HTTP client 呼叫 LLM。
3. **LLM 輸出一律是 JSON 並驗證**：解析失敗要重試一次，仍失敗則回傳明確錯誤，不能把未驗證的內容存進資料庫。
4. **文字位置以原文為準**：`compliance_findings` 的 `start_pos`、`end_pos` 一律指向**使用者看到的原始文案**（Java `String` 的 UTF-16 index，與前端 JavaScript 一致）。檢核前做的正規化（全半形、空白）必須保留對照表，把位置換算回原文。
5. **文案不可覆寫**：每次修改都新增一筆 `copy_versions`，不要 update 舊版本內容。
6. **狀態轉換集中管理**：文案狀態只能透過 `CopyStatus` 的狀態轉換方法改變，不要在各處直接 `setStatus`。

## 程式碼慣例

- 套件以功能分（`product/`、`compliance/`…），每個功能內含 `controller`、`service`、`repository`、`entity`、`dto`。
- Controller 不放商業邏輯；Entity 不直接回傳給前端，一律轉成 DTO。
- 輸入驗證用 Bean Validation（`@Valid`、`@NotBlank`…）。
- 錯誤統一由 `GlobalExceptionHandler` 轉成 SPEC.md 定義的錯誤格式。
- JSON 欄位（`selling_points`、`bullets`）用 MySQL `JSON` 型別，Entity 端以 `@JdbcTypeCode(SqlTypes.JSON)` 對應。
- 命名：類別 PascalCase、方法與變數 camelCase、資料表與欄位 snake_case。
- 註解與 commit message 用繁體中文。

## 測試

- 單元測試**必須 mock `LlmClient`**，不可呼叫真實 LLM。
- 檢核引擎要有測試覆蓋：規則命中、白名單排除、位置換算（含全形字與 emoji）、多條規則重疊。
- 驗收測試集放在 `src/test/resources/acceptance/`，用來計算抓取率與誤報率。

## 安全

- API key、DB 密碼、JWT secret 只能從環境變數讀取，不可寫進程式碼或 commit。
- 送給 LLM 的資料只能是商品與文案內容，不送使用者個資。

## Git

- 分支：`main`（可 demo）、`develop`（整合）、`feature/<功能>`。
- 透過 Pull Request 合併到 `develop`，至少一位組員 review。
- Commit 格式：`<類型>: <說明>`，類型用 `feat`、`fix`、`refactor`、`test`、`docs`、`chore`。

## 不要做的事

- 不要修改 `docs/SPEC.md` 的 API 路徑或回傳格式，除非使用者明確要求；這會影響前端。
- 不要新增 SPEC.md 範圍外的功能（例如直接上架到電商平台）。
- 不要為了讓測試通過而放寬檢核邏輯或刪除測試。
