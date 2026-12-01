-- 商品資料表。selling_points 是 JSON 陣列，例如 ["冷泡 4 小時即可飲用", "台灣高山茶葉"]
CREATE TABLE products (
    id             BIGINT       NOT NULL AUTO_INCREMENT,
    category_id    BIGINT       NOT NULL,
    name           VARCHAR(100) NOT NULL,
    spec           VARCHAR(200),
    ingredients    TEXT,
    origin         VARCHAR(50),
    selling_points JSON         NOT NULL,
    channel        VARCHAR(30)  NOT NULL,
    created_by     BIGINT       NOT NULL,
    created_at     DATETIME(6)  NOT NULL,
    updated_at     DATETIME(6)  NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_products_category FOREIGN KEY (category_id) REFERENCES categories (id),
    CONSTRAINT fk_products_created_by FOREIGN KEY (created_by) REFERENCES users (id)
);
