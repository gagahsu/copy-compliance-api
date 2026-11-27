package com.example.copycompliance.common.exception;

/** AI 服務額度或速率限制（LLM_RATE_LIMITED） */
public class LlmRateLimitedException extends ApiException {

    public LlmRateLimitedException(String message) {
        super(ErrorCode.LLM_RATE_LIMITED, message);
    }
}
