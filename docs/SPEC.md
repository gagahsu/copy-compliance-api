# copy-compliance-api 後端規格書

版本：v0.2（POC）——v0.2 併入實作時的補充，變更紀錄見 `docs/SPEC-NOTES.md`
前端規格：`copy-compliance-web/docs/SPEC.md`

## 1. 目標與範圍

驗證三件事：

1. 不同使用者輸入同一份商品資料，產出的文案結構、語氣、長度一致。
2. 系統能抓出文案中已知的違規詞句，並說明理由、給出改寫。
3. 業主試用後認為可用於實際工作。

| 項目 | POC 範圍 | 後續擴充 |
| --- | --- | --- |
| 品類 | 食品（系統架構為品類通用） | 化粧品、醫療器材等 |
| 產出 | 文字文案（標題、三點賣點、描述） | 商品圖卡、短影音 |
| 文案來源 | 系統生成、匯入廠商文案；可附一張商品圖一起檢核 | 多張圖片、影片 |
| 法規 | 食安法第 28 條及其認定準則 | 公平交易法、消保法 |
| 流程 | 生成、檢核、改寫、審核、匯出 | 直接上架電商平台 |

## 2. 角色

| 角色 | 代碼 | 權限 |
| --- | --- | --- |
| 採購人員 | `BUYER` | 建立商品、生成或匯入文案、檢核、改寫、送審、匯出 |
| 審核主管 | `REVIEWER` | 檢視送審文案、核准或退回、匯出 |
| 管理員 | `ADMIN` | 維護品類、規則庫、文案模板；可做所有操作 |

## 3. 系統架構

```
Angular 19 前端
   │ REST / JSON（JWT）
   ▼
Spring Boot 4.2 後端（Java 21）
   ├── 文案服務（生成、匯入、版本）──┐
   ├── 檢核服務（規則比對＋語意判斷）─┼──► LlmClient ──► 外部免費 LLM（OpenAI 相容 API）
   ├── 審核流程（狀態機、權限、匯出）  │
   └── 管理功能（品類、規則、模板）    │
   │                                   
   ▼ Spring Data JPA
MySQL 8
```

前端不直接呼叫 LLM；所有模型呼叫都經過後端的 `LlmClient` 介面。

## 4. 資料模型

字元集一律 `utf8mb4`。所有表都有 `created_at`、`updated_at`（以下省略）。

### categories 品類

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| id | BIGINT PK | |
| code | VARCHAR(30) UNIQUE | `FOOD`、`COSMETIC`… |
| name | VARCHAR(50) | 顯示名稱 |
| legal_summary | TEXT | 給 LLM 語意判斷用的法規摘要 |
| brand_guide | TEXT | 品牌語氣規範（語氣、字數、禁用詞） |
| image_style_guide | TEXT NULL | 圖片風格規範（背景、光線、構圖、文字排版、禁止元素），產生圖文 prompt 用 |
| image_check_guide | TEXT NULL | 圖片檢核規範：禁止出現的畫面元素，每行一項，寫明風險等級、條文依據與理由，給 LLM 檢核商品圖用。NULL 時只檢核圖上文字 |
| enabled | BOOLEAN | |

### users 使用者

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| id | BIGINT PK | |
| name | VARCHAR(50) | |
| email | VARCHAR(100) UNIQUE | 登入帳號 |
| password_hash | VARCHAR(100) | BCrypt |
| role | VARCHAR(20) | `BUYER` / `REVIEWER` / `ADMIN` |

### products 商品

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| id | BIGINT PK | |
| category_id | BIGINT FK | |
| name | VARCHAR(100) | 品名 |
| spec | VARCHAR(200) | 規格（容量、重量） |
| ingredients | TEXT | 成分 |
| origin | VARCHAR(50) | 產地 |
| selling_points | JSON | 賣點陣列，最多 5 點 |
| channel | VARCHAR(30) | 目標通路 |
| created_by | BIGINT FK users | |

### copy_templates 文案模板

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| id | BIGINT PK | |
| category_id | BIGINT FK | |
| channel | VARCHAR(30) | 適用通路 |
| template_body | TEXT | 提示詞模板（含 `{{name}}` 等佔位符） |
| few_shot_examples | JSON | 2～3 篇範例文案 |
| version | INT | |
| enabled | BOOLEAN | |

### copies 文案

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| id | BIGINT PK | |
| product_id | BIGINT FK | |
| source | VARCHAR(20) | `GENERATED` / `IMPORTED` |
| status | VARCHAR(20) | 見第 6 節狀態機 |
| current_version | INT | 目前版本號 |
| created_by | BIGINT FK users | |

### copy_versions 文案版本

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| id | BIGINT PK | |
| copy_id | BIGINT FK | |
| version_no | INT | 從 1 開始，(copy_id, version_no) UNIQUE |
| title | VARCHAR(100) | |
| bullets | JSON | 三點賣點 |
| description | TEXT | 商品描述 |
| template_id | BIGINT FK NULL | 匯入的文案為 NULL |
| llm_model | VARCHAR(100) NULL | 生成時使用的模型 |
| image_prompt | TEXT NULL | 依核准定稿產生的圖文 prompt。文案內容不可修改，此欄是附加資料，可重新產生 |
| image_id | BIGINT FK copy_images NULL | 這個版本附的商品圖；沒有圖片為 NULL。新增版本時沿用上一版的圖片 |
| image_text | TEXT NULL | 檢核時由 LLM 從圖片讀出的文字（每行一段），圖上文字的檢核結果位置指向這份文字。重新檢核會覆蓋 |

> 檢核時，標題、賣點、描述會組成一份「檢核全文」，組合規則固定為：`title` + `\n` + 各 bullet 以 `\n` 串接 + `\n` + `description`。`start_pos` / `end_pos` 指向這份全文。前端必須用同樣規則組字串。

### copy_images 商品圖

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| id | BIGINT PK | |
| copy_id | BIGINT FK | 上傳到哪份文案 |
| content_type | VARCHAR(30) | `image/jpeg` / `image/png` / `image/webp`（由檔案內容判斷，不相信上傳時宣稱的類型） |
| size_bytes | INT | 檔案大小，上限 5 MB |
| content | LONGBLOB | 圖片本體 |

> 圖片獨立成一張表，版本只記 `image_id`：改文字產生新版本時不用複製圖片，查詢版本也不會順便讀出幾 MB 的圖片。

### compliance_rules 法規規則

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| id | BIGINT PK | |
| category_id | BIGINT FK | |
| rule_code | VARCHAR(30) UNIQUE | 例：`FD-MED-001` |
| match_type | VARCHAR(20) | `KEYWORD` / `REGEX` |
| pattern | VARCHAR(200) | 比對內容 |
| risk_level | VARCHAR(10) | `HIGH` / `MEDIUM` / `HINT` / `ALLOW` |
| legal_basis | VARCHAR(100) | 例：準則第 5 條第 1 款 |
| reason | VARCHAR(300) | 給使用者看的說明 |
| suggestion | VARCHAR(300) | 改寫方向 |
| enabled | BOOLEAN | |

`ALLOW` 即白名單（認定準則附件一、二的可用詞句），命中時會抵銷其他規則在同一範圍的命中。

### compliance_findings 檢核結果

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| id | BIGINT PK | |
| copy_version_id | BIGINT FK | |
| rule_id | BIGINT FK NULL | 語意判斷層產生的結果可為 NULL |
| source | VARCHAR(20) | `TEXT` 文案、`IMAGE_TEXT` 圖上文字、`IMAGE_ELEMENT` 圖片畫面元素 |
| detector | VARCHAR(10) | `RULE` / `LLM` |
| matched_text | VARCHAR(300) | `IMAGE_ELEMENT` 時是畫面元素的描述，例如「穿白袍的醫師」 |
| start_pos / end_pos | INT | `TEXT`：檢核全文中的位置；`IMAGE_TEXT`：`image_text` 中的位置；`IMAGE_ELEMENT`：沒有位置，固定為 0。`end_pos` 不含 |
| risk_level | VARCHAR(10) | `HIGH` / `MEDIUM` / `HINT` |
| legal_basis | VARCHAR(100) | |
| reason | VARCHAR(300) | |
| suggestion | VARCHAR(500) | 具體改寫文字 |

### review_logs 審核紀錄

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| id | BIGINT PK | |
| copy_id | BIGINT FK | |
| reviewer_id | BIGINT FK users | |
| action | VARCHAR(10) | `APPROVE` / `REJECT` |
| comment | VARCHAR(500) | 退回時必填 |

## 5. 檢核引擎

### 5.1 流程

1. **組全文**：依第 4 節規則組成檢核全文。
2. **正規化**：全形英數轉半形、連續空白合併，並建立「正規化後位置 → 原文位置」對照表。
3. **規則比對層**：載入該品類所有啟用中的規則，`KEYWORD` 做子字串比對、`REGEX` 用 `Pattern`，取得所有命中與位置。
4. **語意判斷層**：呼叫 LLM，輸入品類的 `legal_summary`、已命中的規則清單、檢核全文，要求找出「沒寫明但暗示療效或誇大」的句子（見 5.3）。
5. **合併**：同一範圍若規則層與 LLM 都命中，保留規則層結果；範圍重疊者保留風險較高的一筆。
6. **白名單排除**：被 `ALLOW` 規則完整覆蓋的命中予以移除。

> 實作上規則層命中後立即換算回原文位置，合併與白名單排除都在原文位置上進行；位置換算是單調的，結果與上述順序相同。語意判斷層本來就以 `quote` 在原文中定位。
>
> 環境變數 `SEMANTIC_CHECK_ENABLED=false` 時略過語意判斷層，只用規則比對層（沒有 LLM 時仍可開發與 Demo）。
7. **位置換算**：用對照表把位置換回原文，寫入 `compliance_findings`。
8. **圖片檢核**（版本有附圖時）：呼叫看得懂圖片的 LLM（見 5.3），一次取得兩樣東西：
   - **圖上文字**：存進 `image_text`，再對它跑一次第 2～7 步（規則比對＋語意判斷），結果的 `source` 為 `IMAGE_TEXT`。
   - **違規畫面元素**：依品類 `image_check_guide` 判斷，結果的 `source` 為 `IMAGE_ELEMENT`、`detector` 為 `LLM`。

> 圖片檢核一定要呼叫 LLM，不受 `SEMANTIC_CHECK_ENABLED` 影響（關掉時只略過圖上文字的語意判斷）。沒有設定 `LLM_VISION_MODEL` 時，有附圖的版本檢核會回傳 `502 LLM_BAD_RESPONSE`；移除圖片即可繼續。

### 5.2 風險等級與送審

| 等級 | 對應 | 送審 |
| --- | --- | --- |
| `HIGH` | 準則第 5 條（醫療效能） | 存在任一筆即不可送審 |
| `MEDIUM` | 準則第 4 條（不實、誇張、易生誤解） | 可送審，審核頁會顯示 |
| `HINT` | 需佐證的用語（最、第一、100%） | 可送審 |

送審條件看的是最新版本**所有**檢核結果，圖片的結果（`IMAGE_TEXT`、`IMAGE_ELEMENT`）也一樣：有任一筆 `HIGH` 就不能送審。

### 5.3 LLM 呼叫約定

`LlmClient` 介面：

```java
public interface LlmClient {
    String chat(String systemPrompt, String userPrompt, LlmOptions options);
    String chatWithImage(String systemPrompt, String userPrompt, LlmImage image, LlmOptions options);
}
```

- 實作以 OpenAI 相容的 `/chat/completions` 呼叫，`base-url`、`api-key`、`model` 從環境變數讀取。
- `chatWithImage` 改用 `vision-model`（環境變數 `LLM_VISION_MODEL`，Groq 為 `qwen/qwen3.8-27b`），圖片以 base64 data URL 放在 user 訊息的 `image_url`。
- 生成文案：`temperature` 0.2 以下；檢核：`temperature` 0。
- 一律要求只輸出 JSON，後端以 DTO 解析並驗證；失敗重試 1 次，仍失敗回傳 `502 LLM_BAD_RESPONSE`。
- LLM 服務回 429（速率限制）或 402（額度不足）時回傳 `503 LLM_RATE_LIMITED`。
- 逾時 30 秒；免費方案若回 429，回傳 `503 LLM_RATE_LIMITED`，前端提示稍後再試。

生成文案的輸出格式：

```json
{ "title": "string", "bullets": ["string", "string", "string"], "description": "string" }
```

語意判斷的輸出格式（`quote` 必須是全文中原封不動的片段，後端用它找位置；找不到就丟棄該筆）：

```json
{
  "findings": [
    { "quote": "string", "riskLevel": "HIGH|MEDIUM|HINT", "legalBasis": "string", "reason": "string", "suggestion": "string" }
  ]
}
```

產生圖文 prompt：LLM 只寫英文畫面描述（不超過 120 字，含文字擺放位置；不寫文字內容、不出現醫療意象，風格依品類 `image_style_guide`），輸出格式：

```json
{ "scene": "string" }
```

後端再把核准定稿的標題與賣點**原封不動**附加在後面組成 `image_prompt`，LLM 無法改動圖上的文字：

```
<scene>

Render ONLY the following Traditional Chinese text in the image, exactly as written (do not translate, change, or add any other text, numbers, logos or badges):
- Headline: 「<title>」
- Labels: 「<bullet1>」 「<bullet2>」 「<bullet3>」
```

圖片檢核的輸出格式（`text` 是圖上所有文字，依閱讀順序每行一段，沒有文字時為空字串；`elements` 只列出符合 `image_check_guide` 的畫面元素）：

```json
{
  "text": "string",
  "elements": [
    { "element": "string", "riskLevel": "HIGH|MEDIUM|HINT", "legalBasis": "string", "reason": "string", "suggestion": "string" }
  ]
}
```

`element` 用中文描述看到的東西（例如「穿白袍的醫師拿著商品」），欄位不完整或等級不合法的元素直接丟棄。

## 6. 文案狀態機

```
DRAFT ──檢核──► CHECKED ──送審──► SUBMITTED ──核准──► APPROVED
  ▲               │                  │
  └──新增版本─────┘                  └──退回──► REJECTED ──新增版本──► DRAFT
```

| 動作 | 允許的起始狀態 | 結果狀態 | 條件 |
| --- | --- | --- | --- |
| 檢核 | DRAFT | CHECKED | |
| 新增版本 | DRAFT、CHECKED、REJECTED | DRAFT（並自動檢核 → CHECKED） | |
| 上傳或移除圖片 | DRAFT、CHECKED、REJECTED | 同「新增版本」：文字不變、換掉圖片 | |
| 送審 | CHECKED | SUBMITTED | 最新版本無 HIGH |
| 核准 | SUBMITTED | APPROVED | 角色 REVIEWER / ADMIN |
| 退回 | SUBMITTED | REJECTED | 必填 comment |

不合法的轉換回傳 `409 INVALID_STATE`。非 APPROVED 的文案匯出也回傳 `409 INVALID_STATE`。

可見範圍：採購人員（BUYER）只能查看、操作自己建立的文案；審核主管與管理員可以查看全部，管理員可以操作全部。

## 7. API

前綴 `/api/v1`。除登入外都需 `Authorization: Bearer <token>`。

### 7.1 錯誤格式

```json
{ "code": "INVALID_STATE", "message": "文案狀態為 SUBMITTED，無法新增版本", "details": {} }
```

| HTTP | code | 情境 |
| --- | --- | --- |
| 400 | `VALIDATION_ERROR` | 欄位驗證失敗，`details` 列出各欄位錯誤 |
| 401 | `UNAUTHORIZED` | 未登入或 token 過期 |
| 403 | `FORBIDDEN` | 角色無權限 |
| 404 | `NOT_FOUND` | |
| 409 | `INVALID_STATE` | 狀態轉換不合法 |
| 422 | `HIGH_RISK_EXISTS` | 送審時仍有高風險 |
| 502 | `LLM_BAD_RESPONSE` | LLM 回傳格式錯誤 |
| 503 | `LLM_RATE_LIMITED` | LLM 額度或速率限制 |

### 7.2 端點

| Method | 路徑 | 用途 | 角色 |
| --- | --- | --- | --- |
| POST | /auth/login | 登入，回傳 token 與使用者資訊 | 公開 |
| GET | /auth/me | 目前使用者 | 全部 |
| GET | /categories | 啟用中的品類 | 全部 |
| GET | /categories/all | 所有品類（含停用），後台用 | ADMIN |
| POST / PUT | /categories, /categories/{id} | 品類維護 | ADMIN |
| GET | /products | 商品列表（分頁） | 全部 |
| POST | /products | 建立商品 | BUYER |
| GET / PUT | /products/{id} | 商品詳情、修改 | BUYER |
| GET | /copies?status=&page= | 文案列表（分頁、依狀態篩選） | 全部 |
| GET | /copies/{id} | 文案詳情（含最新版本、檢核結果） | 全部 |
| GET | /copies/{id}/versions | 所有版本 | 全部 |
| POST | /copies/generate | 依商品與模板生成文案 | BUYER |
| POST | /copies/import | 匯入現成文案 | BUYER |
| POST | /copies/{id}/check | 檢核最新版本 | BUYER |
| POST | /copies/{id}/versions | 新增版本並自動檢核 | BUYER |
| POST | /copies/{id}/image | 上傳商品圖（multipart，欄位 `file`）：以目前文字＋新圖片建立新版本並自動檢核，回 201 與文案詳情。只收 JPEG、PNG、WebP，5 MB 以內，否則 400 VALIDATION_ERROR | BUYER |
| DELETE | /copies/{id}/image | 移除商品圖：以目前文字建立沒有圖片的新版本並自動檢核；目前版本沒有圖片時 409 INVALID_STATE | BUYER |
| GET | /copies/{id}/versions/{versionNo}/image | 取得該版本的圖片（回傳圖片本體與 Content-Type）；沒有圖片 404 | 全部 |
| POST | /copies/{id}/image-prompt | 依核准定稿產生圖文 prompt，存在該版本上；僅 APPROVED，否則 409 INVALID_STATE；不改變狀態 | BUYER |
| POST | /copies/{id}/submit | 送審 | BUYER |
| POST | /copies/{id}/review | 核准或退回 | REVIEWER |
| GET | /copies/{id}/export?format=txt\|csv | 匯出定稿（僅 APPROVED），含圖片 prompt；csv 賣點欄位數依版本內容 | BUYER / REVIEWER |
| GET | /rules?categoryId= | 規則列表 | ADMIN |
| POST / PUT | /rules, /rules/{id} | 規則維護 | ADMIN |
| POST | /rules/import | CSV 批次匯入規則 | ADMIN |
| GET | /templates?categoryId= | 模板列表（生成文案選模板、商品表單的通路選項都會用到） | 全部 |
| POST / PUT | /templates, /templates/{id} | 模板維護 | ADMIN |

### 7.3 主要請求與回應

`POST /copies/generate`

```json
{ "productId": 1, "templateId": 3 }
```

`POST /copies/import`

```json
{ "productId": 1, "title": "…", "bullets": ["…", "…", "…"], "description": "…" }
```

`POST /copies/{id}/versions`

```json
{ "title": "…", "bullets": ["…", "…", "…"], "description": "…" }
```

`POST /copies/{id}/review`

```json
{ "action": "REJECT", "comment": "第二點賣點語氣太誇張" }
```

`GET /copies/{id}` 回應：

```json
{
  "id": 7,
  "productId": 1,
  "productName": "冷泡烏龍茶包",
  "source": "IMPORTED",
  "status": "CHECKED",
  "currentVersion": {
    "versionNo": 2,
    "title": "…",
    "bullets": ["…", "…", "…"],
    "description": "…",
    "fullText": "…",
    "imagePrompt": null,
    "hasImage": true,
    "imageText": "三高族群首選\n冷泡烏龍"
  },
  "check": {
    "summary": { "high": 1, "medium": 1, "hint": 0 },
    "submittable": false,
    "findings": [
      {
        "id": 31,
        "matchedText": "改善便秘",
        "start": 18,
        "end": 22,
        "riskLevel": "HIGH",
        "source": "TEXT",
        "detector": "RULE",
        "legalBasis": "準則第 5 條第 1 款",
        "reason": "涉及改善疾病症狀，屬醫療效能",
        "suggestion": "改為描述口感或飲用情境，例如「清爽順口，適合飯後來一杯」"
      }
    ]
  },
  "reviewLogs": []
}
```

`fullText` 由後端提供，前端標色直接使用，避免兩邊組字串不一致。

`hasImage` 表示這個版本有沒有附圖，圖片本體用 `GET /copies/{id}/versions/{versionNo}/image` 另外取得。`imageText` 是檢核時讀出的圖上文字（沒有圖片或還沒檢核為 `null`）；`source` 為 `IMAGE_TEXT` 的結果，`start`/`end` 指向 `imageText`，`IMAGE_ELEMENT` 的結果沒有位置（`start`、`end` 為 0）。圖片的結果沒辦法直接改字，前端請使用者換一張圖。

`check` 在狀態為 `DRAFT` 時為 `null`，代表最新版本尚未完成檢核（例如 LLM 失敗），前端顯示「重新檢核」。

分頁回應（`GET /products`、`GET /copies`）一律為以下格式，`page` 從 0 開始，查詢參數為 `page`、`size`（最大 100）：

```json
{ "content": [], "page": 0, "size": 20, "totalElements": 0, "totalPages": 0 }
```

`GET /copies` 的 `content` 每一筆：

```json
{
  "id": 7, "productId": 1, "productName": "冷泡烏龍茶包", "source": "IMPORTED", "status": "SUBMITTED",
  "currentVersion": 2, "title": "…", "createdByName": "採購小王", "updatedAt": "2026-11-27T10:00:00",
  "summary": { "high": 0, "medium": 1, "hint": 0 }
}
```

待審清單的「送審時間」使用 `updatedAt`。

`GET /copies/{id}/versions` 回應（舊到新）：

```json
[
  {
    "version": { "versionNo": 1, "title": "…", "bullets": ["…", "…", "…"], "description": "…", "fullText": "…", "imagePrompt": null, "hasImage": false, "imageText": null, "createdAt": "…" },
    "summary": { "high": 1, "medium": 0, "hint": 0 }
  }
]
```

改寫建議（`suggestion`）若剛好寫成 `改為「詞句」`，前端提供「採用建議」直接替換；其他寫法視為說明，前端提供「修改這裡」（打開編輯並選取命中文字），說明中 `「…」` 括起來的例句會變成可點選的替換按鈕。撰寫說明型建議時，請把可直接使用的例句放在 `「」` 裡。

## 8. 種子資料

首次啟動（`spring.sql.init` 或 `CommandLineRunner`）載入：

- 使用者：buyer、reviewer、admin 各一（密碼寫在 `.env.example` 註解）
- 品類：`FOOD`，含法規摘要、品牌規範、圖片風格規範與圖片檢核規範
- 規則：依認定準則第 4、5 條與衛福部 Q&A 例句整理的第一批規則，另含附件一、二的 `ALLOW` 白名單
- 模板：一份通用電商通路模板

規則 CSV 欄位：`rule_code,category_code,match_type,pattern,risk_level,legal_basis,reason,suggestion`

## 9. 非功能需求

- 單篇生成＋檢核 15 秒內完成；規則比對層 1 秒內。
- 每筆 finding 都要有 `legal_basis` 與 `reason`。
- 祕密資訊只從環境變數讀取。
- 免費 LLM 可能以輸入資料訓練，業主提供的範例須先去識別化。
- 商品圖會送給 LLM：只上傳商品圖，不要上傳含有人臉、姓名、電話等個資的圖片。
- 上傳的圖片以檔案開頭的位元組判斷格式，副檔名或 Content-Type 不符的一律拒絕。

## 10. 驗收

測試集 30 篇（15 篇含已知違規詞句、15 篇合規），放在 `src/test/resources/acceptance/`。

| 項目 | 標準 |
| --- | --- |
| 高風險抓取率 | 100% |
| 誤報 | 合規文案被標為 HIGH 不超過 2 篇 |
| 可追溯 | 每筆 finding 都有條文與理由 |
| 一致性 | 3 位使用者輸入同一商品，結構、字數區間、語氣一致 |
| 流程 | HIGH 無法送審；退回後可修改重送 |
| 品類通用 | 不改程式即可新增品類並完成一次檢核 |

## 11. 法規來源

- 《食品安全衛生管理法》第 28 條
- 衛福部〈食品及相關產品標示宣傳廣告涉及不實誇張易生誤解或醫療效能認定準則〉（含附件一、二）
- 衛福部該準則 Q&A 例句

檢核結果僅供風險提示，不構成法律意見。
