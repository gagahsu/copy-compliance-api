package com.example.copycompliance.auth.dto;

import com.example.copycompliance.user.dto.UserResponse;

/** 登入成功的回應：token 與使用者資訊 */
public record LoginResponse(String token, UserResponse user) {
}
