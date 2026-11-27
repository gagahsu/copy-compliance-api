package com.example.copycompliance.common.exception;

/** 仍有高風險詞句（HIGH_RISK_EXISTS） */
public class HighRiskExistsException extends ApiException {

    public HighRiskExistsException(String message) {
        super(ErrorCode.HIGH_RISK_EXISTS, message);
    }
}
