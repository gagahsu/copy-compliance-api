package com.example.copycompliance.llm;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import com.example.copycompliance.common.exception.LlmBadResponseException;
import com.example.copycompliance.copy.dto.GeneratedCopy;

import tools.jackson.databind.json.JsonMapper;

/** 單元測試一律 mock LlmClient，不呼叫真實 LLM */
class LlmJsonCallerTest {

    private static final String GOOD = """
            {"title":"冷泡烏龍","bullets":["一","二","三"],"description":"好喝"}""";

    private final LlmClient llmClient = mock(LlmClient.class);
    private final LlmJsonCaller caller = new LlmJsonCaller(llmClient, JsonMapper.builder().build());

    private GeneratedCopy call() {
        return caller.call("s", "u", LlmOptions.forGeneration(), GeneratedCopy.class, GeneratedCopy::isValid);
    }

    @Test
    @DisplayName("回覆被包在 ```json 裡也能解析")
    void codeFence() {
        when(llmClient.chat(anyString(), anyString(), any())).thenReturn("好的：\n```json\n" + GOOD + "\n```");

        assertThat(call().title()).isEqualTo("冷泡烏龍");
    }

    @Test
    @DisplayName("第一次格式錯誤會重試，第二次成功就回傳")
    void retryOnce() {
        when(llmClient.chat(anyString(), anyString(), any())).thenReturn("不是 JSON", GOOD);

        assertThat(call().bullets()).hasSize(3);
        verify(llmClient, times(2)).chat(anyString(), anyString(), any());
    }

    @Test
    @DisplayName("兩次都沒通過驗證（只有兩點賣點）丟 LlmBadResponseException")
    void failAfterRetry() {
        String twoBullets = """
                {"title":"t","bullets":["一","二"],"description":"d"}""";
        when(llmClient.chat(anyString(), anyString(), any())).thenReturn(twoBullets);

        assertThatThrownBy(this::call).isInstanceOf(LlmBadResponseException.class);
        verify(llmClient, times(2)).chat(anyString(), anyString(), any());
    }
}
