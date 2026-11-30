# copy-compliance-api

商品文案生成＋法規檢核系統的後端 API（Spring Boot）。

採購人員填寫商品資料即可產出風格一致的商品文案，並在上架前自動標出可能違反法規的詞句、提供合規改寫建議，最後經主管審核後匯出定稿。

> POC 階段只建置「食品」品類，法規依據為《食品安全衛生管理法》第 28 條及衛福部「食品及相關產品標示宣傳廣告涉及不實誇張易生誤解或醫療效能認定準則」。系統設計為品類通用，新增品類只需匯入該品類的文案規範與法規規則，不需修改程式。

前端專案：[copy-compliance-web](../copy-compliance-web)

## 功能

- 商品資料管理與模板化文案生成（使用者不需撰寫提示詞）
- 匯入廠商現成文案
- 法規檢核：規則比對層＋ LLM 語意判斷層，標示風險等級、條文依據與理由
- 合規改寫建議，改寫後自動重新檢核
- 送審、審核（核准／退回）、匯出定稿
- 品類、法規規則庫、文案模板與品牌規範的後台維護

## 技術棧

| 項目 | 選用 |
| --- | --- |
| 語言 | Java 21 |
| 框架 | Spring Boot 4.2（Web、Data JPA、Security、Validation） |
| 建置 | Gradle 8.14 以上或 9.x（Groovy DSL） |
| 資料庫 | MySQL 8 |
| 驗證 | JWT |
| API 文件 | springdoc-openapi 3.x（Swagger UI，需選支援 Spring Boot 4 的版本） |
| LLM | 免費 LLM 方案，透過 OpenAI 相容 API 呼叫，可由設定檔替換 |
| 測試 | JUnit 5、Mockito、Spring Boot Test |

## 快速開始

### 1. 前置需求

- JDK 21
- MySQL 8（或使用 Docker）
- 一組免費 LLM 的 API key（需支援 OpenAI 相容格式）

### 2. 建立資料庫

```sql
CREATE DATABASE copy_compliance CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

或用 Docker：

```bash
docker run -d --name cc-mysql -p 3306:3306 \
  -e MYSQL_ROOT_PASSWORD=root \
  -e MYSQL_DATABASE=copy_compliance \
  mysql:8 --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci
```

### 3. 設定環境變數

複製 `.env.example` 為 `.env`，填入以下設定（**不要把 `.env` commit 進 repo**）：

| 變數 | 說明 | 範例 |
| --- | --- | --- |
| `DB_URL` | JDBC 連線字串 | `jdbc:mysql://localhost:3306/copy_compliance` |
| `DB_USERNAME` | 資料庫帳號 | `root` |
| `DB_PASSWORD` | 資料庫密碼 | `root` |
| `JWT_SECRET` | JWT 簽章金鑰（至少 32 字元） | — |
| `LLM_BASE_URL` | OpenAI 相容 API 位址 | — |
| `LLM_API_KEY` | LLM API key | — |
| `LLM_MODEL` | 模型名稱 | — |
| `SEMANTIC_CHECK_ENABLED` | 是否啟用 LLM 語意判斷層，沒有 LLM 時設 `false` | `true` |

### 4. 啟動

```bash
./gradlew bootRun
```

- API：<http://localhost:8080/api/v1>
- Swagger UI：<http://localhost:8080/swagger-ui.html>

首次啟動會由 Flyway 載入種子資料：預設帳號（buyer@example.com／buyer123、reviewer@example.com／reviewer123、admin@example.com／admin123）、食品品類、第一批食品法規規則與一份文案模板。

### 5. 測試

```bash
./gradlew test
```

單元測試一律 mock LLM，不會呼叫外部服務；測試使用記憶體資料庫 H2，不需要啟動 MySQL。驗收測試集在 `src/test/resources/acceptance/`。

## 專案結構

```
src/main/java/.../copycompliance/
├── auth/          登入、JWT
├── user/          使用者與角色
├── category/      品類（含法規摘要、品牌規範）
├── product/       商品資料
├── template/      文案模板
├── copy/          文案與版本
├── compliance/    規則庫、檢核引擎、檢核結果
├── review/        送審、審核紀錄、匯出
├── llm/           LlmClient 介面與實作
└── common/        例外處理、共用設定
```

## 文件

- [docs/SPEC.md](docs/SPEC.md)：後端規格書（資料模型、API、檢核引擎、狀態機）
- [docs/tutorial/index.html](docs/tutorial/index.html)：前後端交錯的逐步教學（課程首頁與路線圖，用瀏覽器開啟）
- [docs/RULE-REVIEW.md](docs/RULE-REVIEW.md)：食品法規規則審閱清單（給法規審閱者）
- [docs/SPEC-NOTES.md](docs/SPEC-NOTES.md)：規格 v0.1 → v0.2 的變更紀錄
- [CLAUDE.md](CLAUDE.md)：給 Claude Code 的專案開發指引

## 免責聲明

本系統的檢核結果僅供風險提示，不構成法律意見。「未標示風險」不代表一定合法，最終仍需人工確認。
