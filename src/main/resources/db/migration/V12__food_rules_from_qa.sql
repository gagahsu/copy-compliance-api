-- 依衛福部食藥署〈認定準則 Q&A〉（108.08.09）的例句修正與補充食品規則。只會更嚴格，不放寬既有規則。
-- Q&A 例句的分類：A1 第 4 條第 1 項第 3 款、A2 第 4 條第 1 項第 4 款、A3 第 5 條第 1 款、A4 第 5 條第 2 款、A5 第 5 條第 3 款。

-- 1. 補腎屬中藥材效能（A5，第 5 條第 3 款），從 FD-MED-006 移出；壯陽、強精屬 A3
UPDATE compliance_rules SET pattern = '(壯陽|強精|增強性功能)', reason = '宣稱改善特定生理情形，屬醫療效能（Q&A A3 例句：壯陽、強精）', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-MED-006';
-- 2. 解肝毒屬「導致疾病有關之體內成分」（A4，第 5 條第 2 款），從 FD-MED-007 移出
UPDATE compliance_rules SET pattern = '(護肝|保肝|修復肝臟)', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-MED-007';
-- 3. 清血屬醫療效能（A3），從 FD-EXG-002（MEDIUM）移到新的 HIGH 規則；排毒素仍屬 A1
UPDATE compliance_rules SET pattern = '排毒', reason = '涉及改變人體生理功能，易生誤解（Q&A A1 例句：排毒素）', updated_at = CURRENT_TIMESTAMP(6) WHERE rule_code = 'FD-EXG-002';

INSERT INTO compliance_rules (category_id, rule_code, match_type, pattern, risk_level, legal_basis, reason, suggestion, enabled, created_at, updated_at) VALUES
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-MED-009', 'REGEX', '(解肝毒|降肝脂)', 'HIGH', '準則第 5 條第 2 款', '宣稱減輕或降低導致疾病有關之體內成分，屬醫療效能（Q&A A4 例句）', '刪除此宣稱', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-MED-010', 'REGEX', '(補腎|溫腎|滋腎|固腎|健脾|補脾|益脾|溫脾|和胃|養胃|補胃|益胃|溫胃|翻胃|養心|清心火|補心|寧心|瀉心|鎮心|強心|清肺|宣肺|潤肺|傷肺|溫肺|補肺|瀉肺|疏肝|養肝|瀉肝|鎮肝|澀腸|潤腸|活血|化瘀)', 'HIGH', '準則第 5 條第 3 款', '涉及中藥材效能，屬醫療效能（Q&A A5 例句）', '刪除此宣稱，改為描述風味與食用情境', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-MED-011', 'REGEX', '(清血|淨化血液|改善血濁)', 'HIGH', '準則第 5 條第 1 款', '宣稱改善血液狀態，屬醫療效能（Q&A A3 例句：清血、改善血濁）', '刪除此宣稱', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-MED-012', 'REGEX', '(恢復視力|防止便秘|利尿|改善過敏體質|減輕過敏性皮膚病|治失眠|防止貧血|改善血濁|調整內分泌|防止更年期的提早|消滯|降肝火|改善喉嚨發炎|祛痰|止喘|消除心律不整|解毒)', 'HIGH', '準則第 5 條第 1 款', '涉及預防、改善或減輕疾病或症狀，屬醫療效能（Q&A A3 例句）', '刪除此宣稱，改為描述口感或食用情境', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-EXG-008', 'REGEX', '(保護眼睛|增加血管彈性|強化細胞功能|增智|補腦|增強記憶力|改善體質|解酒|清除自由基|分解有害物質|改善更年期障礙|平胃氣|防止口臭|豐胸|預防乳房下垂|增高|使頭髮烏黑|延遲衰老|防止老化|改善皺紋|塑身|纖體)', 'MEDIUM', '準則第 4 條第 1 項第 3 款', '涉及維持或改變人體器官、組織、生理或外觀之功能，易生誤解（Q&A A1 例句）', '改為描述成分來源或食用感受', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-EXG-009', 'REGEX', '((衛署|部授|署授衛)食字|FDA.{0,3}字第|衛生署(食字號|配方審查))', 'MEDIUM', '準則第 4 條第 1 項第 4 款', '引用機關公文書字號或類似意義詞句，易生誤解（依法令應標示的核准字號除外）', '刪除公文書字號', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6));
