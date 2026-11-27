package com.example.copycompliance.auth.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * application.yml 的 app.jwt.* 設定。
 *
 * @param secret            簽章金鑰，至少 32 個字元，從環境變數 JWT_SECRET 讀取
 * @param expirationMinutes token 有效分鐘數
 */
@ConfigurationProperties(prefix = "app.jwt")
public record JwtProperties(String secret, long expirationMinutes) {
}
