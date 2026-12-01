package com.example.copycompliance.review;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.hamcrest.Matchers;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import com.example.copycompliance.llm.LlmClient;
import com.example.copycompliance.support.CopyTestHelper;
import com.example.copycompliance.support.TestUsers;

/** 送審與審核流程（SPEC 第 10 節：HIGH 無法送審；退回後可修改重送） */
@SpringBootTest
@AutoConfigureMockMvc
class ReviewApiTest {

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private LlmClient llmClient;

    private int productId;

    @BeforeEach
    void setUp() throws Exception {
        when(llmClient.chat(anyString(), anyString(), any())).thenReturn("{\"findings\": []}");
        productId = CopyTestHelper.createProduct(mockMvc, TestUsers.buyer());
    }

    private void review(int copyId, String json, int expectedStatus) throws Exception {
        mockMvc.perform(post("/api/v1/copies/" + copyId + "/review").with(TestUsers.reviewer())
                .contentType(MediaType.APPLICATION_JSON).content(json))
                .andExpect(status().is(expectedStatus));
    }

    @Test
    @DisplayName("有 HIGH 時送審回傳 422 HIGH_RISK_EXISTS")
    void highRiskCannotSubmit() throws Exception {
        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.buyer(), productId, "冷泡烏龍", "降血壓好幫手");

        mockMvc.perform(post("/api/v1/copies/" + copyId + "/submit").with(TestUsers.buyer()))
                .andExpect(status().isUnprocessableContent())
                .andExpect(jsonPath("$.code").value("HIGH_RISK_EXISTS"));
    }

    @Test
    @DisplayName("退回必填理由；退回後可新增版本並重新送審；核准後可匯出")
    void rejectThenResubmitThenApprove() throws Exception {
        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.buyer(), productId, "冷泡烏龍", "清爽順口");

        mockMvc.perform(post("/api/v1/copies/" + copyId + "/submit").with(TestUsers.buyer()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("SUBMITTED"));

        // 審核中不能匯出、不能新增版本
        mockMvc.perform(get("/api/v1/copies/" + copyId + "/export").with(TestUsers.buyer()))
                .andExpect(status().isConflict());

        review(copyId, "{\"action\": \"REJECT\"}", 400);
        review(copyId, "{\"action\": \"REJECT\", \"comment\": \"第二點賣點語氣太誇張\"}", 200);

        mockMvc.perform(get("/api/v1/copies/" + copyId).with(TestUsers.buyer()))
                .andExpect(jsonPath("$.status").value("REJECTED"))
                .andExpect(jsonPath("$.reviewLogs[0].comment").value("第二點賣點語氣太誇張"))
                .andExpect(jsonPath("$.reviewLogs[0].reviewerName").value("審核陳經理"));

        mockMvc.perform(post("/api/v1/copies/" + copyId + "/versions").with(TestUsers.buyer())
                .contentType(MediaType.APPLICATION_JSON).content("""
                        { "title": "冷泡烏龍", "bullets": ["清香", "回甘", "方便"], "description": "清爽順口" }
                        """))
                .andExpect(jsonPath("$.status").value("CHECKED"));
        mockMvc.perform(post("/api/v1/copies/" + copyId + "/submit").with(TestUsers.buyer()))
                .andExpect(status().isOk());
        review(copyId, "{\"action\": \"APPROVE\"}", 200);

        mockMvc.perform(get("/api/v1/copies/" + copyId + "/export?format=csv").with(TestUsers.buyer()))
                .andExpect(status().isOk())
                .andExpect(header().string("Content-Disposition", Matchers.containsString("copy-" + copyId + ".csv")))
                .andExpect(content().string(Matchers.containsString("\"清香\",\"回甘\",\"方便\"")));
        mockMvc.perform(get("/api/v1/copies/" + copyId + "/export?format=txt").with(TestUsers.reviewer()))
                .andExpect(status().isOk())
                .andExpect(content().string(Matchers.startsWith("冷泡烏龍\n")));
    }

    @Test
    @DisplayName("採購人員不能審核（403）")
    void buyerCannotReview() throws Exception {
        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.buyer(), productId, "冷泡烏龍", "清爽");

        mockMvc.perform(post("/api/v1/copies/" + copyId + "/review").with(TestUsers.buyer())
                .contentType(MediaType.APPLICATION_JSON).content("{\"action\": \"APPROVE\"}"))
                .andExpect(status().isForbidden());
    }
}
