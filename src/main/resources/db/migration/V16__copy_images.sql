-- 商品圖檢核：文案版本可以附一張商品圖，檢核時一併檢查「圖上文字」與「違規畫面元素」。

-- 1. 圖片獨立成一張表，版本只記 image_id：
--    改文字產生新版本時不用複製圖片，查詢版本也不會順便讀出幾 MB 的圖片
CREATE TABLE copy_images (
    id           BIGINT      NOT NULL AUTO_INCREMENT,
    copy_id      BIGINT      NOT NULL,
    content_type VARCHAR(30) NOT NULL,
    size_bytes   INT         NOT NULL,
    content      LONGBLOB    NOT NULL,
    created_at   DATETIME(6) NOT NULL,
    updated_at   DATETIME(6) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_images_copy FOREIGN KEY (copy_id) REFERENCES copies (id)
);

-- 2. 版本附的圖片，以及檢核時從圖片讀出的文字（圖上文字的檢核結果位置指向它）
ALTER TABLE copy_versions ADD COLUMN image_id BIGINT;
ALTER TABLE copy_versions ADD COLUMN image_text TEXT;
ALTER TABLE copy_versions ADD CONSTRAINT fk_versions_image FOREIGN KEY (image_id) REFERENCES copy_images (id);

-- 3. 檢核結果的來源：TEXT 文案、IMAGE_TEXT 圖上文字、IMAGE_ELEMENT 圖片畫面元素。舊資料都是文案
ALTER TABLE compliance_findings ADD COLUMN source VARCHAR(20) NOT NULL DEFAULT 'TEXT';

-- 4. 品類的圖片檢核規範：禁止出現的畫面元素（和規則一樣是資料，由後台維護）
--    每行一項：畫面元素｜風險等級｜條文依據｜理由
ALTER TABLE categories ADD COLUMN image_check_guide TEXT;

UPDATE categories
SET image_check_guide = '醫師、護理師、白袍、聽診器、藥丸、膠囊、針筒、點滴、醫院或診所場景｜HIGH｜食安法第 28 條第 2 項｜以醫療意象暗示商品有醫療效能
人體器官、血管、病灶示意圖，或血壓計、血糖機等醫療器材｜HIGH｜準則第 5 條第 1 款｜暗示可改善或預防疾病
身材前後對比、體重計、量尺量腰圍｜MEDIUM｜準則第 4 條｜暗示減重瘦身，易生誤解
健康食品標章（小綠人）或其他認證標章｜HINT｜健康食品管理法｜需確認已取得該標章，未取得不可使用',
    updated_at = CURRENT_TIMESTAMP(6)
WHERE code = 'FOOD';
