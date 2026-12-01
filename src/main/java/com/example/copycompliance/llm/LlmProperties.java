package com.example.copycompliance.llm;

import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * application.yml 的 app.llm.* 設定，值來自環境變數 LLM_BASE_URL、LLM_API_KEY、LLM_MODEL。
 *
 * @param baseUrl        OpenAI 相容 API 的位址，例如 https://api.groq.com/openai/v1
 * @param timeoutSeconds 逾時秒數（SPEC：30 秒）
 */
@ConfigurationProperties(prefix = "app.llm")
public record LlmProperties(String baseUrl, String apiKey, String model, int timeoutSeconds) {
}
