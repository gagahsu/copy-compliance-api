-- 品類資料表。欄位定義見 docs/SPEC.md 第 4 節。
CREATE TABLE categories (
    id            BIGINT       NOT NULL AUTO_INCREMENT,
    code          VARCHAR(30)  NOT NULL,
    name          VARCHAR(50)  NOT NULL,
    legal_summary TEXT,
    brand_guide   TEXT,
    enabled       BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at    DATETIME(6)  NOT NULL,
    updated_at    DATETIME(6)  NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uk_categories_code UNIQUE (code)
);
