package com.example.copycompliance.common.exception;

/** 找不到資料（NOT_FOUND） */
public class NotFoundException extends ApiException {

    public NotFoundException(String message) {
        super(ErrorCode.NOT_FOUND, message);
    }
}
