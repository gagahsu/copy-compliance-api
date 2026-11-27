# 規格變更紀錄（v0.1 → v0.2）

實作時發現 `docs/SPEC.md` 有幾處沒寫清楚或彼此衝突。以下 11 項經使用者確認後，已全部寫入 SPEC.md v0.2，這份文件保留作為變更紀錄。

| # | 項目 | SPEC 原文 | 目前做法 | 原因 |
|---|------|-----------|----------|------|
| 1 | `GET /templates` 角色 | ADMIN | 所有登入者可查詢；新增、修改仍只有 ADMIN | 採購人員生成文案要選模板（前端 SPEC 4.3），商品表單的通路選項也要從 API 取得（前端 CLAUDE.md 原則 5） |
| 2 | 後台品類列表 | `GET /categories` 只回傳啟用中的品類 | 新增 `GET /categories/all`（ADMIN），包含停用的品類 | 管理員需要看到並重新啟用停用的品類 |
| 3 | 分頁格式 | 只寫「分頁」 | `{ content, page, size, totalElements, totalPages }`，page 從 0 開始 | 不直接回傳 Spring 的 Page 物件，格式才穩定 |
| 4 | `GET /copies/{id}/versions` 回應 | 未定義 | `[{ version: {versionNo, title, bullets, description, fullText, createdAt}, summary: {high, medium, hint} }]` | 版本紀錄頁需要各版本的高／中風險數（前端 SPEC 4.5） |
| 5 | `GET /copies` 回應 | 未定義 | 每列含 productName、title、status、currentVersion、createdByName、updatedAt、summary | 待審清單需要送審人、送審時間、中風險數（前端 SPEC 4.6）；送審時間目前用 updatedAt |
| 6 | 採購人員可見範圍 | 未定義 | 採購人員只能查看、操作自己建立的文案；主管與管理員可看全部 | 「我的文案」的語意 |
| 7 | `check` 欄位 | 未定義 DRAFT 時的內容 | 狀態 DRAFT 時 `check` 為 null（最新版本尚未完成檢核，例如 LLM 失敗） | 前端據此顯示「重新檢核」 |
| 8 | 檢核流程順序 | 5.1：先合併（第 5 步）再白名單（第 6 步） | 白名單排除與合併都在原文位置上進行；規則層命中後立即換算回原文位置 | 位置換算是單調的，結果相同；語意判斷層本來就以原文定位 |
| 9 | 「採用建議」判斷 | 「改寫建議是說明而不是可直接替換的句子時，按鈕改為複製建議」 | suggestion 剛好寫成 `改為「…」` 才可直接替換，其他寫法都只能複製 | 需要明確規則；規則庫維護時依此格式撰寫 |
| 10 | 匯出時機 | 匯出（僅 APPROVED） | 非 APPROVED 回 409 INVALID_STATE | 沿用狀態錯誤碼 |
| 11 | 語意判斷層開關 | 未定義 | 環境變數 `SEMANTIC_CHECK_ENABLED=false` 時只用規則比對層 | 沒有 LLM key 時仍可開發與 Demo 檢核功能 |
