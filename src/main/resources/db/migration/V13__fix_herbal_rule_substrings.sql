-- 中藥材效能規則（FD-MED-010）用子字串比對，常見字組合會誤判：
--   「口感溫和胃不刺激」含「和胃」、「打了一劑強心針」含「強心」。
-- 用 regex 的「前面不是」(?<!…) 與「後面不是」(?!…) 排除這兩種寫法；單獨出現的「和胃」「強心」仍會被抓。
UPDATE compliance_rules
SET pattern = REPLACE(REPLACE(pattern, '|和胃|', '|(?<!溫)和胃|'), '|強心|', '|強心(?!針)|'),
    updated_at = CURRENT_TIMESTAMP(6)
WHERE rule_code = 'FD-MED-010';
