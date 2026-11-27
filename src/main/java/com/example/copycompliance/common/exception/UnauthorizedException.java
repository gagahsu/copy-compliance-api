package com.example.copycompliance.common.exception;

/** 未登入或登入已過期（UNAUTHORIZED） */
public class UnauthorizedException extends ApiException {

    public UnauthorizedException(String message) {
        super(ErrorCode.UNAUTHORIZED, message);
    }
}
