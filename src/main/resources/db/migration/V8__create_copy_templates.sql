-- 文案模板：template_body 是提示詞模板，含 {{name}} 等佔位符；few_shot_examples 是範例文案（JSON 字串陣列）
CREATE TABLE copy_templates (
    id                BIGINT      NOT NULL AUTO_INCREMENT,
    category_id       BIGINT      NOT NULL,
    channel           VARCHAR(30) NOT NULL,
    template_body     TEXT        NOT NULL,
    few_shot_examples JSON        NOT NULL,
    version           INT         NOT NULL DEFAULT 1,
    enabled           BOOLEAN     NOT NULL DEFAULT TRUE,
    created_at        DATETIME(6) NOT NULL,
    updated_at        DATETIME(6) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_templates_category FOREIGN KEY (category_id) REFERENCES categories (id)
);
