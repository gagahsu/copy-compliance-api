package com.example.copycompliance.user.dto;

import com.example.copycompliance.user.entity.Role;
import com.example.copycompliance.user.entity.User;

/** 回傳給前端的使用者資料（不含密碼雜湊） */
public record UserResponse(Long id, String name, String email, Role role) {

    public static UserResponse from(User user) {
        return new UserResponse(user.getId(), user.getName(), user.getEmail(), user.getRole());
    }
}
