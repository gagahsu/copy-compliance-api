package com.example.copycompliance.common.exception;

import org.springframework.http.HttpStatus;

/**
 * 錯誤代碼與對應的 HTTP 狀態碼，照 docs/SPEC.md 第 7.1 節。
 * 前端依 code 顯示中文訊息，所以名稱不能隨意更改。
 */
public enum ErrorCode {
    VALIDATION_ERROR(HttpStatus.BAD_REQUEST),
    UNAUTHORIZED(HttpStatus.UNAUTHORIZED),
    FORBIDDEN(HttpStatus.FORBIDDEN),
    NOT_FOUND(HttpStatus.NOT_FOUND),
    INVALID_STATE(HttpStatus.CONFLICT),
    HIGH_RISK_EXISTS(HttpStatus.UNPROCESSABLE_CONTENT),
    LLM_BAD_RESPONSE(HttpStatus.BAD_GATEWAY),
    LLM_RATE_LIMITED(HttpStatus.SERVICE_UNAVAILABLE),
    /** 未預期的錯誤（程式 bug），SPEC 歸在「其他」 */
    INTERNAL_ERROR(HttpStatus.INTERNAL_SERVER_ERROR);

    private final HttpStatus status;

    ErrorCode(HttpStatus status) {
        this.status = status;
    }

    public HttpStatus getStatus() {
        return status;
    }
}
