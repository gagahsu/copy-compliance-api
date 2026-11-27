package com.example.copycompliance.common.exception;

/** 狀態轉換不合法（INVALID_STATE） */
public class InvalidStateException extends ApiException {

    public InvalidStateException(String message) {
        super(ErrorCode.INVALID_STATE, message);
    }
}
