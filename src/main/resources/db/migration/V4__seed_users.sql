-- 預設帳號（POC 用）。密碼寫在 .env.example 的註解：buyer123、reviewer123、admin123
INSERT INTO users (name, email, password_hash, role, created_at, updated_at) VALUES
('採購小王', 'buyer@example.com',    '$2a$10$kVzzRi3oH3ey.8gIrAMX1eP0OJiSzdXfhzFaiCttTz52JV.fh3YCK', 'BUYER',    CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
('審核陳經理', 'reviewer@example.com', '$2a$10$NMMf5KB9/8TDC.GzflQCcuOgXrJjctT/REFW7UgH9Sk/q52FzAFK.', 'REVIEWER', CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6)),
('系統管理員', 'admin@example.com',    '$2a$10$ArJ4S0tLWwvjwzqov9QV6eGkgaIh6br0aTIbS9YPIBHY0j.bfhtxm', 'ADMIN',    CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6));
