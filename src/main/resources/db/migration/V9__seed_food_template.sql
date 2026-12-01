-- 種子資料：食品品類的通用電商模板。佔位符可用：{{name}}、{{spec}}、{{ingredients}}、{{origin}}、{{sellingPoints}}、{{channel}}
INSERT INTO copy_templates (category_id, channel, template_body, few_shot_examples, version, enabled, created_at, updated_at)
VALUES (
    (SELECT id FROM categories WHERE code = 'FOOD'),
    '電商',
    '請為以下商品撰寫「{{channel}}」通路使用的商品文案。

品名：{{name}}
規格：{{spec}}
成分：{{ingredients}}
產地：{{origin}}
賣點：
{{sellingPoints}}

要求：
1. 標題 30 字以內，點出品名與最大特色。
2. 三點賣點，每點 30 字以內，從上面的賣點改寫，不要編造沒有提供的資訊。
3. 描述 150 至 300 字，描寫口感、香氣、食用情境與產地。',
    -- 用 JSON_ARRAY 建立 JSON 陣列：MySQL 與測試用的 H2 都支援
    JSON_ARRAY(
        '標題：阿里山高山烏龍茶包｜冷熱皆宜的清香好茶
賣點：
- 海拔 1200 公尺茶園，茶湯清澈帶花香
- 立體茶包設計，冷泡 4 小時即可飲用
- 單包 3 公克，上班出遊方便攜帶
描述：來自阿里山的高山烏龍，茶葉在雲霧中慢慢生長，香氣清雅、尾韻回甘。熱水沖泡三分鐘就能享受溫潤茶香；夏天放進冷水瓶冷藏一個下午，就是一壺清爽順口的冷泡茶。立體茶包讓茶葉有足夠空間舒展，每一口都喝得到完整風味，適合辦公室午後、戶外野餐或飯後解膩。',
        '標題：台南關廟鳳梨乾｜酸甜果香無負擔的天然零嘴
賣點：
- 嚴選關廟金鑽鳳梨，切片低溫烘焙
- 保留果肉纖維口感，酸甜平衡
- 夾鏈袋包裝，開封後也方便保存
描述：關廟鳳梨以甜度高、果香濃聞名。我們選用當季成熟的金鑽鳳梨，切成厚片後低溫慢烘，讓水分慢慢散去、果香留下來。一口咬下先是明亮的酸，接著是溫和的甜，嚼勁十足。下午嘴饞時來一片，或切丁拌進優格、燕麥，都是簡單又有滋味的搭配。'
    ),
    1,
    TRUE,
    CURRENT_TIMESTAMP(6),
    CURRENT_TIMESTAMP(6)
);
