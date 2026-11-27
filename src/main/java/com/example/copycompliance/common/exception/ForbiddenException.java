package com.example.copycompliance.common.exception;

/** 角色符合、但不能操作這筆資料（例如採購人員修改別人的文案）（FORBIDDEN） */
public class ForbiddenException extends ApiException {

    public ForbiddenException(String message) {
        super(ErrorCode.FORBIDDEN, message);
    }
}
