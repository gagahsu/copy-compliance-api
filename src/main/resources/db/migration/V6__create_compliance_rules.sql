-- 法規規則。match_type：KEYWORD（子字串）或 REGEX（正規表示式）
-- risk_level：HIGH / MEDIUM / HINT，ALLOW 代表白名單（可使用的詞句）
CREATE TABLE compliance_rules (
    id          BIGINT       NOT NULL AUTO_INCREMENT,
    category_id BIGINT       NOT NULL,
    rule_code   VARCHAR(30)  NOT NULL,
    match_type  VARCHAR(20)  NOT NULL,
    pattern     VARCHAR(200) NOT NULL,
    risk_level  VARCHAR(10)  NOT NULL,
    legal_basis VARCHAR(100) NOT NULL,
    reason      VARCHAR(300) NOT NULL,
    suggestion  VARCHAR(300),
    enabled     BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at  DATETIME(6)  NOT NULL,
    updated_at  DATETIME(6)  NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uk_rules_code UNIQUE (rule_code),
    CONSTRAINT fk_rules_category FOREIGN KEY (category_id) REFERENCES categories (id)
);
