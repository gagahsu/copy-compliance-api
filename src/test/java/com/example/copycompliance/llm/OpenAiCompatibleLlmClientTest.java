package com.example.copycompliance.llm;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.header;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.jsonPath;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withStatus;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;

import com.example.copycompliance.common.exception.LlmBadResponseException;
import com.example.copycompliance.common.exception.LlmRateLimitedException;

/** 用 MockRestServiceServer 假裝是 LLM 服務，檢查請求格式與錯誤處理 */
class OpenAiCompatibleLlmClientTest {

    private final RestClient.Builder builder = RestClient.builder().baseUrl("https://llm.example.com/v1");
    private final MockRestServiceServer server = MockRestServiceServer.bindTo(builder).build();
    private final OpenAiCompatibleLlmClient client = new OpenAiCompatibleLlmClient(builder.build(),
            new LlmProperties("https://llm.example.com/v1", "key-123", "free-model", 30, "vision-model"));

    @Test
    @DisplayName("呼叫 /chat/completions 並取出第一個 choice 的內容")
    void chat() {
        server.expect(requestTo("https://llm.example.com/v1/chat/completions"))
                .andExpect(header("Authorization", "Bearer key-123"))
                .andRespond(withSuccess("""
                        {"id":"x","choices":[{"index":0,"message":{"role":"assistant","content":"{\\"a\\":1}"}}]}
                        """, MediaType.APPLICATION_JSON));

        assertThat(client.chat("s", "u", LlmOptions.forCheck())).isEqualTo("{\"a\":1}");
    }

    @Test
    @DisplayName("HTTP 429 轉成 LlmRateLimitedException（503）")
    void rateLimited() {
        server.expect(requestTo("https://llm.example.com/v1/chat/completions"))
                .andRespond(withStatus(HttpStatus.TOO_MANY_REQUESTS));

        assertThatThrownBy(() -> client.chat("s", "u", LlmOptions.forCheck()))
                .isInstanceOf(LlmRateLimitedException.class);
    }

    @Test
    @DisplayName("HTTP 402（帳號額度不足）也轉成 LlmRateLimitedException")
    void paymentRequired() {
        server.expect(requestTo("https://llm.example.com/v1/chat/completions"))
                .andRespond(withStatus(HttpStatus.PAYMENT_REQUIRED));

        assertThatThrownBy(() -> client.chat("s", "u", LlmOptions.forCheck()))
                .isInstanceOf(LlmRateLimitedException.class);
    }

    @Test
    @DisplayName("帶圖片呼叫：改用 vision model，user 訊息是「文字＋圖片 data URL」")
    void chatWithImage() {
        server.expect(requestTo("https://llm.example.com/v1/chat/completions"))
                .andExpect(jsonPath("$.model").value("vision-model"))
                .andExpect(jsonPath("$.messages[1].content[0].type").value("text"))
                .andExpect(jsonPath("$.messages[1].content[0].text").value("u"))
                .andExpect(jsonPath("$.messages[1].content[1].type").value("image_url"))
                .andExpect(jsonPath("$.messages[1].content[1].image_url.url").value("data:image/png;base64,AQID"))
                .andRespond(withSuccess("""
                        {"choices":[{"message":{"content":"{}"}}]}
                        """, MediaType.APPLICATION_JSON));

        LlmImage image = new LlmImage(new byte[] { 1, 2, 3 }, "image/png");
        assertThat(client.chatWithImage("s", "u", image, LlmOptions.forCheck())).isEqualTo("{}");
    }

    @Test
    @DisplayName("沒設定 vision model 時不呼叫服務，直接丟 LlmBadResponseException")
    void chatWithImageWithoutVisionModel() {
        OpenAiCompatibleLlmClient noVision = new OpenAiCompatibleLlmClient(builder.build(),
                new LlmProperties("https://llm.example.com/v1", "key-123", "free-model", 30, ""));

        assertThatThrownBy(() -> noVision.chatWithImage("s", "u", new LlmImage(new byte[] { 1 }, "image/png"),
                LlmOptions.forCheck())).isInstanceOf(LlmBadResponseException.class)
                .hasMessageContaining("LLM_VISION_MODEL");
    }
}
