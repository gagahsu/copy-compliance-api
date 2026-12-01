package com.example.copycompliance.auth.dto;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;

/** 登入請求 */
public record LoginRequest(
        @NotBlank(message = "請輸入 email") @Email(message = "email 格式不正確") String email,
        @NotBlank(message = "請輸入密碼") String password) {
}
