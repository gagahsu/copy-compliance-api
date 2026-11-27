-- 食品品類的第一批規則（依認定準則第 4、5 條與衛福部 Q&A 例句整理，POC 節錄）。
-- 規則是資料：新增或修改規則請新增 migration，或從後台維護，不要改 Java 程式。
-- 注意：檢核結果僅供風險提示，不構成法律意見。
-- suggestion 若寫成「改為「詞句」」的格式，前端會提供「採用建議」直接替換；其他寫法前端提供「複製建議」。
-- pattern 不要使用反斜線：MySQL 字串裡的反斜線會被當成跳脫字元。
INSERT INTO compliance_rules (category_id, rule_code, match_type, pattern, risk_level, legal_basis, reason, suggestion, enabled, created_at, updated_at) VALUES
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-MED-001', 'REGEX', '(降低|降|控制|穩定|調節)(血壓|血糖|血脂|膽固醇|尿酸)', 'HIGH', '準則第 5 條第 1 款', '宣稱改善特定生理指標，涉及預防或改善疾病，屬醫療效能', '改為描述風味或食用情境，例如「清爽好入口，適合日常搭配」', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-MED-002', 'REGEX', '(治療|治癒|根治|醫治|療效|藥效)', 'HIGH', '準則第 5 條第 1 款', '使用治療、療效等字眼，屬宣稱醫療效能', '刪除療效用語，改為描述產品特色', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-MED-003', 'REGEX', '(預防|改善|減輕|緩解|消除|遠離)(便秘|失眠|糖尿病|高血壓|癌症|感冒|過敏|關節炎|痛風|腹瀉|頭痛|三高|疾病)', 'HIGH', '準則第 5 條第 1 款', '宣稱預防、改善或減輕疾病，屬醫療效能', '改為描述口感或飲用情境，例如「清爽順口，適合飯後來一杯」', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-MED-004', 'REGEX', '(抗癌|防癌|抑制腫瘤|殺死癌細胞)', 'HIGH', '準則第 5 條第 1 款', '宣稱預防或治療癌症，屬醫療效能', '刪除此宣稱', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-MED-005', 'REGEX', '(消炎|消腫|止痛|止咳|退燒)', 'HIGH', '準則第 5 條第 2 款', '宣稱減輕疾病造成的症狀，屬醫療效能', '刪除此宣稱，改為描述風味', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-MED-006', 'REGEX', '(壯陽|補腎|強精|增強性功能)', 'HIGH', '準則第 5 條第 1 款', '宣稱改善特定生理情形，屬醫療效能', '刪除此宣稱', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-MED-007', 'REGEX', '(護肝|保肝|解肝毒|修復肝臟)', 'HIGH', '準則第 5 條第 1 款', '宣稱改善特定器官機能，屬醫療效能', '刪除此宣稱', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-EXG-001', 'REGEX', '(增強|提升|提高|強化)(免疫力|抵抗力)', 'MEDIUM', '準則第 4 條', '一般食品宣稱增強免疫力，易生誤解', '改為「營養補給」', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-EXG-002', 'REGEX', '(排毒|淨化血液|清血)', 'MEDIUM', '準則第 4 條', '誇張且無科學依據的生理功效宣稱', '刪除此宣稱', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-EXG-003', 'REGEX', '(瘦身|減肥|燃脂|消脂|甩油|窈窕)', 'MEDIUM', '準則第 4 條', '宣稱減重或燃燒脂肪，誇張易生誤解', '改為「低熱量」並附上營養標示數據', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-EXG-004', 'REGEX', '(美白|淡斑|抗老|回春|青春永駐|除皺)', 'MEDIUM', '準則第 4 條', '食品宣稱美容功效，超過食品本質', '改為「青春美麗」', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-EXG-005', 'REGEX', '(醫師|醫生|藥師|營養師)(推薦|指定|認證|背書)', 'MEDIUM', '準則第 4 條', '以醫事人員推薦暗示功效，易生誤解', '刪除推薦用語', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-EXG-006', 'REGEX', '(幫助|促進|改善)(消化|吸收|新陳代謝|入睡|睡眠|排便)', 'MEDIUM', '準則第 4 條', '宣稱調整生理機能，可能易生誤解（附件可用詞句除外）', '使用附件可用詞句，例如「幫助消化」「促進新陳代謝」', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-EXG-007', 'REGEX', '(喝了|吃了)就(瘦|好|健康|不累)', 'MEDIUM', '準則第 4 條', '保證效果的誇張用語', '改為描述食用感受，例如「喝起來清爽無負擔」', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-SUB-001', 'REGEX', '最(好|佳|優|強|棒|有效|頂級|純)', 'HINT', '準則第 4 條（需佐證）', '絕對性用語需有客觀佐證資料', '備妥佐證，或改為「深受喜愛」', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-SUB-002', 'REGEX', '(第一|No[.]1|NO[.]1|冠軍)', 'HINT', '準則第 4 條（需佐證）', '排名用語需有可查證的來源', '註明排名來源與期間，或刪除', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-SUB-003', 'REGEX', '100 ?%', 'HINT', '準則第 4 條（需佐證）', '百分之百用語需有檢驗報告佐證', '改為「嚴選」', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-SUB-004', 'REGEX', '(唯一|獨家|零添加|無添加)', 'HINT', '準則第 4 條（需佐證）', '唯一、無添加等用語需有佐證', '備妥成分或檢驗資料', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-001', 'KEYWORD', '幫助消化', 'ALLOW', '準則附件一', '通常可使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-002', 'KEYWORD', '促進新陳代謝', 'ALLOW', '準則附件一', '通常可使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-003', 'KEYWORD', '使排便順暢', 'ALLOW', '準則附件一', '通常可使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-004', 'KEYWORD', '調整體質', 'ALLOW', '準則附件一', '通常可使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-005', 'KEYWORD', '營養補給', 'ALLOW', '準則附件一', '通常可使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-006', 'KEYWORD', '青春美麗', 'ALLOW', '準則附件一', '通常可使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-007', 'KEYWORD', '調節生理機能', 'ALLOW', '準則附件一', '通常可使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6));
