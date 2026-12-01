package com.example.copycompliance.common.exception;

/** AI 回應格式錯誤（LLM_BAD_RESPONSE） */
public class LlmBadResponseException extends ApiException {

    public LlmBadResponseException(String message) {
        super(ErrorCode.LLM_BAD_RESPONSE, message);
    }
}
