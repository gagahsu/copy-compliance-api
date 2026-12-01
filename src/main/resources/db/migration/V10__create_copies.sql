-- 文案、文案版本、檢核結果、審核紀錄
CREATE TABLE copies (
    id              BIGINT      NOT NULL AUTO_INCREMENT,
    product_id      BIGINT      NOT NULL,
    source          VARCHAR(20) NOT NULL,
    status          VARCHAR(20) NOT NULL,
    current_version INT         NOT NULL,
    created_by      BIGINT      NOT NULL,
    created_at      DATETIME(6) NOT NULL,
    updated_at      DATETIME(6) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_copies_product FOREIGN KEY (product_id) REFERENCES products (id),
    CONSTRAINT fk_copies_created_by FOREIGN KEY (created_by) REFERENCES users (id)
);

-- 文案版本：每次修改都新增一筆，不覆寫舊版本
CREATE TABLE copy_versions (
    id          BIGINT       NOT NULL AUTO_INCREMENT,
    copy_id     BIGINT       NOT NULL,
    version_no  INT          NOT NULL,
    title       VARCHAR(100) NOT NULL,
    bullets     JSON         NOT NULL,
    description TEXT         NOT NULL,
    template_id BIGINT,
    llm_model   VARCHAR(100),
    created_at  DATETIME(6)  NOT NULL,
    updated_at  DATETIME(6)  NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uk_copy_versions UNIQUE (copy_id, version_no),
    CONSTRAINT fk_versions_copy FOREIGN KEY (copy_id) REFERENCES copies (id),
    CONSTRAINT fk_versions_template FOREIGN KEY (template_id) REFERENCES copy_templates (id)
);

-- 檢核結果：start_pos / end_pos 指向「檢核全文」的原文位置（UTF-16 index，end 不含）
CREATE TABLE compliance_findings (
    id              BIGINT       NOT NULL AUTO_INCREMENT,
    copy_version_id BIGINT       NOT NULL,
    rule_id         BIGINT,
    detector        VARCHAR(10)  NOT NULL,
    matched_text    VARCHAR(300) NOT NULL,
    start_pos       INT          NOT NULL,
    end_pos         INT          NOT NULL,
    risk_level      VARCHAR(10)  NOT NULL,
    legal_basis     VARCHAR(100) NOT NULL,
    reason          VARCHAR(300) NOT NULL,
    suggestion      VARCHAR(500),
    created_at      DATETIME(6)  NOT NULL,
    updated_at      DATETIME(6)  NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_findings_version FOREIGN KEY (copy_version_id) REFERENCES copy_versions (id),
    CONSTRAINT fk_findings_rule FOREIGN KEY (rule_id) REFERENCES compliance_rules (id)
);

-- 審核紀錄（第 15 章才會寫入，文案詳情會一起回傳）
CREATE TABLE review_logs (
    id          BIGINT       NOT NULL AUTO_INCREMENT,
    copy_id     BIGINT       NOT NULL,
    reviewer_id BIGINT       NOT NULL,
    action      VARCHAR(10)  NOT NULL,
    comment     VARCHAR(500),
    created_at  DATETIME(6)  NOT NULL,
    updated_at  DATETIME(6)  NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_reviews_copy FOREIGN KEY (copy_id) REFERENCES copies (id),
    CONSTRAINT fk_reviews_reviewer FOREIGN KEY (reviewer_id) REFERENCES users (id)
);
