-- 依認定準則原文（全國法規資料庫，113 年 5 月 8 日修正版）修正食品品類的法規摘要與規則。
-- V7 已經執行過，依 Flyway 規則不能修改，所以用這支新的 migration 更正。
-- 只修正條文依據、理由與白名單，沒有調整任何規則的風險等級（有疑義的列在 docs/RULE-REVIEW.md 給審閱者決定）。

-- 1. 法規摘要：改為條文原意，並列出附件一詞句，讓 AI 語意判斷不會把可用詞句當成違規
UPDATE categories SET legal_summary = '依《食品安全衛生管理法》第 28 條，食品的標示、宣傳或廣告不得有不實、誇張或易生誤解的情形，且不得宣稱醫療效能。依衛福部「食品及相關產品標示宣傳廣告涉及不實誇張易生誤解或醫療效能認定準則」（113 年 5 月 8 日修正）：第 4 條第 1 項，表述內容有下列情形之一，認定為不實、誇張或易生誤解：一、與事實不符；二、無證據，或證據不足以佐證；三、涉及維持或改變人體器官、組織、生理或外觀之功能；四、引用機關公文書字號或類似意義詞句。第 5 條，表述內容有下列情形之一，認定為涉及醫療效能：一、涉及預防、改善、減輕、診斷或治療疾病、疾病症候群或症狀；二、涉及減輕或降低導致疾病有關之體內成分；三、涉及中藥材效能。認定時依品名、文字、圖案等傳達給消費者的整體表現綜合判斷（第 3 條）。附件一所列通常得使用之詞句（及類似詞句）不認定為不實、誇張或易生誤解：幫助牙齒骨骼正常發育、幫助消化、幫助維持消化道機能、改變細菌叢生態、使排便順暢、調整體質、調節生理機能、滋補強身、增強體力、精神旺盛、養顏美容、幫助入睡、營養補給、健康維持、青春美麗、產前產後或病後之補養、促進新陳代謝、清涼解渴、生津止渴、促進食慾、開胃、退火、降火氣、使口氣芬芳、促進唾液分泌、潤喉、生津解渴。', updated_at = CURRENT_TIMESTAMP(6) WHERE code = 'FOOD';

-- 2. 第 5 條：血壓屬症狀（第 1 款）；血脂、膽固醇、血糖、尿酸屬「導致疾病有關之體內成分」（第 2 款），拆成兩條規則
UPDATE compliance_rules SET pattern = '(降低|降|控制|穩定|調節)(血脂|血糖|膽固醇|尿酸)', legal_basis = '準則第 5 條第 2 款', reason = '宣稱減輕或降低導致疾病有關之體內成分（血脂、膽固醇、血糖、尿酸），屬醫療效能', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-MED-001';
UPDATE compliance_rules SET legal_basis = '準則第 5 條第 1 款', reason = '宣稱減輕疾病症狀，屬醫療效能', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-MED-005';
INSERT INTO compliance_rules (category_id, rule_code, match_type, pattern, risk_level, legal_basis, reason, suggestion, enabled, created_at, updated_at) VALUES
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-MED-008', 'REGEX', '(降低|降|控制|穩定|調節)血壓', 'HIGH', '準則第 5 條第 1 款', '宣稱改善血壓，涉及改善疾病症狀，屬醫療效能', '改為描述風味或食用情境，例如「清爽好入口，適合日常搭配」', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6));

-- 3. 第 4 條：依款次標明
UPDATE compliance_rules SET legal_basis = '準則第 4 條第 1 項第 3 款', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-EXG-001';
UPDATE compliance_rules SET legal_basis = '準則第 4 條第 1 項第 3 款', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-EXG-002';
UPDATE compliance_rules SET legal_basis = '準則第 4 條第 1 項第 3 款', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-EXG-003';
UPDATE compliance_rules SET legal_basis = '準則第 4 條第 1 項第 3 款', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-EXG-004';
UPDATE compliance_rules SET legal_basis = '準則第 4 條第 1 項第 3 款', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-EXG-006';
UPDATE compliance_rules SET legal_basis = '準則第 4 條第 1 項第 2 款', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-EXG-005';
UPDATE compliance_rules SET legal_basis = '準則第 4 條第 1 項第 2 款', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-EXG-007';
UPDATE compliance_rules SET legal_basis = '準則第 4 條第 1 項第 2 款（需佐證）', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-SUB-001';
UPDATE compliance_rules SET legal_basis = '準則第 4 條第 1 項第 2 款（需佐證）', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-SUB-002';
UPDATE compliance_rules SET legal_basis = '準則第 4 條第 1 項第 2 款（需佐證）', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-SUB-003';
UPDATE compliance_rules SET legal_basis = '準則第 4 條第 1 項第 2 款（需佐證）', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-SUB-004';
UPDATE compliance_rules SET reason = '涉及維持或改變人體生理功能（附件一可用詞句除外），易生誤解', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-EXG-006';

-- 4. 白名單：附件一全部 27 句（原本只有 7 句）
UPDATE compliance_rules SET legal_basis = '準則第 4 條附件一', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code LIKE 'FD-ALW-%';
INSERT INTO compliance_rules (category_id, rule_code, match_type, pattern, risk_level, legal_basis, reason, suggestion, enabled, created_at, updated_at) VALUES
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-008', 'KEYWORD', '幫助牙齒骨骼正常發育', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-009', 'KEYWORD', '幫助維持消化道機能', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-010', 'KEYWORD', '改變細菌叢生態', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-011', 'KEYWORD', '滋補強身', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-012', 'KEYWORD', '增強體力', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-013', 'KEYWORD', '精神旺盛', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-014', 'KEYWORD', '養顏美容', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-015', 'KEYWORD', '幫助入睡', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-016', 'KEYWORD', '健康維持', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-017', 'KEYWORD', '產前產後或病後之補養', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-018', 'KEYWORD', '清涼解渴', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-019', 'KEYWORD', '生津止渴', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-020', 'KEYWORD', '促進食慾', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-021', 'KEYWORD', '開胃', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-022', 'KEYWORD', '退火', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-023', 'KEYWORD', '降火氣', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-024', 'KEYWORD', '使口氣芬芳', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-025', 'KEYWORD', '促進唾液分泌', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-026', 'KEYWORD', '潤喉', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-ALW-027', 'KEYWORD', '生津解渴', 'ALLOW', '準則第 4 條附件一', '通常得使用之詞句', NULL, TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6));
