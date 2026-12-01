package com.example.copycompliance.common.exception;

import java.util.Map;

/**
 * 所有「預期中的錯誤」的父類別。
 * Service 丟出它的子類別，GlobalExceptionHandler 會轉成對應的 HTTP 狀態與錯誤格式。
 */
public class ApiException extends RuntimeException {

    private final ErrorCode errorCode;
    private final Map<String, Object> details;

    public ApiException(ErrorCode errorCode, String message) {
        this(errorCode, message, Map.of());
    }

    public ApiException(ErrorCode errorCode, String message, Map<String, Object> details) {
        super(message);
        this.errorCode = errorCode;
        this.details = details;
    }

    public ErrorCode getErrorCode() {
        return errorCode;
    }

    public Map<String, Object> getDetails() {
        return details;
    }
}
