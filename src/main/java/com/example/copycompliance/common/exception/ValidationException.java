package com.example.copycompliance.common.exception;

import java.util.Map;

/**
 * 商業規則的驗證錯誤（VALIDATION_ERROR），例如「退回時必須填寫理由」。
 * 欄位格式的驗證交給 Bean Validation（@NotBlank…），這個類別處理 Bean Validation 做不到的情況。
 */
public class ValidationException extends ApiException {

    public ValidationException(String field, String message) {
        super(ErrorCode.VALIDATION_ERROR, message, Map.of(field, message));
    }
}
