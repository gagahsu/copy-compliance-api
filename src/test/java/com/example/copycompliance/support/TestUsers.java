package com.example.copycompliance.support;

import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.jwt;

import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

/**
 * 測試用的「假登入」。在 MockMvc 請求後面加上 .with(TestUsers.buyer())，
 * 就等於帶了一個 BUYER 的 token，不用真的呼叫登入 API。
 * id 對應種子資料：1 = buyer、2 = reviewer、3 = admin。
 */
public final class TestUsers {

    private TestUsers() {
    }

    public static RequestPostProcessor buyer() {
        return user(1L, "BUYER");
    }

    public static RequestPostProcessor reviewer() {
        return user(2L, "REVIEWER");
    }

    public static RequestPostProcessor admin() {
        return user(3L, "ADMIN");
    }

    private static RequestPostProcessor user(Long id, String role) {
        return jwt()
                .jwt(token -> token.subject(String.valueOf(id)).claim("role", role))
                .authorities(new SimpleGrantedAuthority("ROLE_" + role));
    }
}
