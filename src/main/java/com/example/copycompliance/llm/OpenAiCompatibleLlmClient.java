package com.example.copycompliance.llm;

import java.util.List;
import java.util.Map;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

import com.example.copycompliance.common.exception.LlmBadResponseException;
import com.example.copycompliance.common.exception.LlmRateLimitedException;
import com.fasterxml.jackson.annotation.JsonIgnoreProperties;

/**
 * 呼叫 OpenAI 相容的 /chat/completions。免費 LLM 服務大多支援這個格式，
 * 換服務只要改環境變數，不用改程式。
 */
@Component
public class OpenAiCompatibleLlmClient implements LlmClient {

    private static final Logger log = LoggerFactory.getLogger(OpenAiCompatibleLlmClient.class);

    private final RestClient restClient;
    private final LlmProperties properties;

    /** llmRestClient 由 LlmConfig 建立（已設定 base URL 與逾時） */
    public OpenAiCompatibleLlmClient(RestClient llmRestClient, LlmProperties properties) {
        this.restClient = llmRestClient;
        this.properties = properties;
    }

    @Override
    public String chat(String systemPrompt, String userPrompt, LlmOptions options) {
        if (properties.baseUrl() == null || properties.baseUrl().isBlank()) {
            throw new LlmBadResponseException("尚未設定 LLM_BASE_URL，無法呼叫 AI 服務");
        }
        Map<String, Object> body = Map.of(
                "model", properties.model(),
                "temperature", options.temperature(),
                "messages", List.of(
                        Map.of("role", "system", "content", systemPrompt),
                        Map.of("role", "user", "content", userPrompt)));
        try {
            ChatResponse response = restClient.post()
                    .uri("/chat/completions")
                    .contentType(MediaType.APPLICATION_JSON)
                    .header("Authorization", "Bearer " + properties.apiKey())
                    .body(body)
                    .retrieve()
                    // 429 速率限制、402 額度不足（例如帳號未開通付費或免費方案）→ 503 LLM_RATE_LIMITED
                    .onStatus(status -> status.value() == HttpStatus.TOO_MANY_REQUESTS.value()
                            || status.value() == HttpStatus.PAYMENT_REQUIRED.value(), (req, res) -> {
                        log.warn("LLM 服務回應 {}：額度或速率限制", res.getStatusCode().value());
                        throw new LlmRateLimitedException("AI 服務忙碌中或額度不足，請稍後再試");
                    })
                    .body(ChatResponse.class);
            if (response == null || response.choices() == null || response.choices().isEmpty()
                    || response.choices().get(0).message() == null) {
                throw new LlmBadResponseException("AI 服務沒有回傳內容");
            }
            return response.choices().get(0).message().content();
        } catch (RestClientException ex) {
            // 連線失敗、逾時、其他 4xx/5xx。詳細原因只寫 log，不回給前端
            log.warn("LLM 服務呼叫失敗：{}", ex.getMessage());
            throw new LlmBadResponseException("AI 服務呼叫失敗：" + ex.getClass().getSimpleName());
        }
    }

    @Override
    public String modelName() {
        return properties.model();
    }

    /** /chat/completions 回應中我們需要的部分；其他欄位忽略 */
    @JsonIgnoreProperties(ignoreUnknown = true)
    record ChatResponse(List<Choice> choices) {
    }

    @JsonIgnoreProperties(ignoreUnknown = true)
    record Choice(Message message) {
    }

    @JsonIgnoreProperties(ignoreUnknown = true)
    record Message(String content) {
    }
}
