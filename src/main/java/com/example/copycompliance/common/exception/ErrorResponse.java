package com.example.copycompliance.common.exception;

import java.util.Map;

/**
 * 統一的錯誤回應格式：{ "code": "...", "message": "...", "details": {} }
 */
public record ErrorResponse(String code, String message, Map<String, Object> details) {

    public static ErrorResponse of(ErrorCode code, String message) {
        return new ErrorResponse(code.name(), message, Map.of());
    }

    public static ErrorResponse of(ErrorCode code, String message, Map<String, Object> details) {
        return new ErrorResponse(code.name(), message, details);
    }
}
