package com.example.copycompliance.auth.config;

import org.springframework.security.oauth2.jwt.Jwt;

import com.example.copycompliance.user.entity.Role;

/**
 * 目前登入的使用者。從 JWT 的內容取出 id 與角色。
 * Controller 用 {@code @AuthenticationPrincipal Jwt jwt} 取得 token，再呼叫 {@link #from(Jwt)}。
 */
public record CurrentUser(Long id, Role role) {

    public static CurrentUser from(Jwt jwt) {
        return new CurrentUser(Long.valueOf(jwt.getSubject()), Role.valueOf(jwt.getClaimAsString("role")));
    }

    public boolean isAdmin() {
        return role == Role.ADMIN;
    }
}
