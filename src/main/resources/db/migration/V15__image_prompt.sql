-- 圖文 prompt：主管核准後，依定稿產生給 AI 繪圖工具用的圖文商品圖 prompt。
-- 1. 品類的「圖片風格規範」：同品類的商品圖維持一致風格（和 brand_guide 一樣由後台維護）
-- 2. 文案版本上存產生的 prompt：文案內容不變，prompt 是依該版本另外產生的附加資料
-- 圖上的標題與賣點由後端原封不動附加（LLM 只寫畫面描述），所以規範寫「文字怎麼排」，並禁止另加文字。
ALTER TABLE categories ADD COLUMN image_style_guide TEXT;
ALTER TABLE copy_versions ADD COLUMN image_prompt TEXT;

UPDATE categories
SET image_style_guide = '商品攝影風格：白色或淺米色背景、自然柔光、45 度俯拍或正面平拍；商品本體與原料（例如茶葉、穀物、水果）為主角，搭配木質或亞麻材質道具；色調明亮清爽，構圖簡潔留白。
文字排版：標題放在畫面上方留白處，使用粗黑體深色字；賣點以小標籤排在商品旁或畫面下方，字體一致、清楚易讀，不遮住商品。
禁止：核准文案以外的任何文字、標語、數字或標章；醫師、白袍、藥丸、針筒、醫院等醫療意象；身材前後對比、體重計、量尺；其他品牌的標誌。',
    updated_at = CURRENT_TIMESTAMP(6)
WHERE code = 'FOOD';
