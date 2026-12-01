-- 以疾病族群為訴求對象（例如「三高族群日常保養首選」）：暗示產品可預防或改善該疾病，屬醫療效能。
-- 實測時 AI 判斷層只抓到「首選」這個絕對用語（HINT），改寫建議仍保留「三高族群」，所以補一條規則穩定抓取。
-- 「遠離三高」「改善糖尿病」這類動詞＋疾病的寫法已由 FD-MED-003 處理；這條只抓「疾病＋族群」的寫法。
-- 條文依據待法規審閱者確認（見 docs/RULE-REVIEW.md 問題 11）。
INSERT INTO compliance_rules (category_id, rule_code, match_type, pattern, risk_level, legal_basis, reason, suggestion, enabled, created_at, updated_at) VALUES
((SELECT id FROM categories WHERE code = 'FOOD'), 'FD-MED-013', 'REGEX', '(三高|高血壓|高血糖|高血脂|糖尿病|痛風)(族群|患者|病患|病友|朋友)', 'HIGH', '準則第 5 條第 1 款', '以疾病族群為訴求對象，暗示可預防、改善或減輕該疾病，屬醫療效能', '刪除疾病族群訴求，改為一般族群，例如「全家人」「上班族」', TRUE, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6));
