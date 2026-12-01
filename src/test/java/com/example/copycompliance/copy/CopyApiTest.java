package com.example.copycompliance.copy;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.contains;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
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

/**
 * 文案流程整合測試。LlmClient 用 @MockitoBean 換成假的：
 * 系統提示詞含「撰寫助理」時回傳生成結果，含「檢核助理」時回傳語意判斷結果。
 * 這裡沒有加 @Transactional，因為 CopyService 自己分段開交易。
 */
@SpringBootTest
@AutoConfigureMockMvc
class CopyApiTest {

    private static final String NO_FINDINGS = "{\"findings\": []}";

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private LlmClient llmClient;

    private int productId;

    @BeforeEach
    void setUp() throws Exception {
        when(llmClient.modelName()).thenReturn("test-model");
        when(llmClient.chat(contains("檢核助理"), anyString(), any())).thenReturn(NO_FINDINGS);
        productId = CopyTestHelper.createProduct(mockMvc, TestUsers.buyer());
    }

    @Test
    @DisplayName("匯入違規文案：自動檢核，標出 HIGH，不可送審，位置指向 fullText")
    void importAndCheck() throws Exception {
        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.buyer(), productId, "冷泡烏龍", "每天喝幫你降血壓");

        mockMvc.perform(get("/api/v1/copies/" + copyId).with(TestUsers.buyer()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("CHECKED"))
                .andExpect(jsonPath("$.source").value("IMPORTED"))
                .andExpect(jsonPath("$.currentVersion.fullText").value("冷泡烏龍\n清香回甘\n冷熱皆宜\n方便攜帶\n每天喝幫你降血壓"))
                .andExpect(jsonPath("$.check.summary.high").value(1))
                .andExpect(jsonPath("$.check.submittable").value(false))
                .andExpect(jsonPath("$.check.findings[0].matchedText").value("降血壓"))
                .andExpect(jsonPath("$.check.findings[0].start").value(25))
                .andExpect(jsonPath("$.check.findings[0].end").value(28))
                .andExpect(jsonPath("$.check.findings[0].detector").value("RULE"))
                .andExpect(jsonPath("$.check.findings[0].legalBasis").value("準則第 5 條第 1 款"));
    }

    @Test
    @DisplayName("語意判斷層的結果會合併進來；quote 找不到的結果會被丟棄")
    void semanticFindings() throws Exception {
        when(llmClient.chat(contains("檢核助理"), anyString(), any())).thenReturn("""
                {"findings": [
                  {"quote": "喝完整個人都輕盈", "riskLevel": "MEDIUM", "legalBasis": "準則第 4 條", "reason": "暗示減重", "suggestion": "喝起來清爽"},
                  {"quote": "文案裡沒有這句", "riskLevel": "HIGH", "legalBasis": "x", "reason": "x", "suggestion": "x"}
                ]}""");

        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.buyer(), productId, "冷泡烏龍", "喝完整個人都輕盈");

        mockMvc.perform(get("/api/v1/copies/" + copyId).with(TestUsers.buyer()))
                .andExpect(jsonPath("$.check.findings.length()").value(1))
                .andExpect(jsonPath("$.check.findings[0].detector").value("LLM"))
                .andExpect(jsonPath("$.check.submittable").value(true));
    }

    @Test
    @DisplayName("新增版本不覆寫舊版本，重新檢核後高風險消失")
    void addVersion() throws Exception {
        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.buyer(), productId, "冷泡烏龍", "幫你降血壓");

        mockMvc.perform(post("/api/v1/copies/" + copyId + "/versions").with(TestUsers.buyer())
                .contentType(MediaType.APPLICATION_JSON).content("""
                        { "title": "冷泡烏龍", "bullets": ["清香回甘", "冷熱皆宜", "方便攜帶"], "description": "清爽順口" }
                        """))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.currentVersion.versionNo").value(2))
                .andExpect(jsonPath("$.status").value("CHECKED"))
                .andExpect(jsonPath("$.check.submittable").value(true));

        mockMvc.perform(get("/api/v1/copies/" + copyId + "/versions").with(TestUsers.buyer()))
                .andExpect(jsonPath("$.length()").value(2))
                .andExpect(jsonPath("$[0].version.description").value("幫你降血壓"))
                .andExpect(jsonPath("$[0].summary.high").value(1))
                .andExpect(jsonPath("$[1].summary.high").value(0));
    }

    @Test
    @DisplayName("產生圖文 prompt：核准前回 409；核准後 = LLM 畫面描述＋原封不動的標題與賣點")
    void imagePrompt() throws Exception {
        when(llmClient.chat(contains("美術指導"), anyString(), any())).thenReturn("""
                {"scene": "Cold brew oolong tea on a light wooden table, headline at the top"}""");
        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.buyer(), productId, "冷泡烏龍", "清爽順口");

        mockMvc.perform(post("/api/v1/copies/" + copyId + "/image-prompt").with(TestUsers.buyer()))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.code").value("INVALID_STATE"));

        mockMvc.perform(post("/api/v1/copies/" + copyId + "/submit").with(TestUsers.buyer()))
                .andExpect(status().isOk());
        mockMvc.perform(post("/api/v1/copies/" + copyId + "/review").with(TestUsers.reviewer())
                .contentType(MediaType.APPLICATION_JSON).content("{\"action\": \"APPROVE\"}"))
                .andExpect(status().isOk());

        mockMvc.perform(post("/api/v1/copies/" + copyId + "/image-prompt").with(TestUsers.buyer()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("APPROVED"))
                .andExpect(jsonPath("$.currentVersion.imagePrompt").value(Matchers.allOf(
                        Matchers.startsWith("Cold brew oolong tea on a light wooden table"),
                        Matchers.containsString("Headline: 「冷泡烏龍」"),
                        Matchers.containsString("Labels: 「清香回甘」 「冷熱皆宜」 「方便攜帶」"))));
    }

    @Test
    @DisplayName("產生圖文 prompt：審核主管不能操作")
    void imagePromptForbiddenForReviewer() throws Exception {
        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.buyer(), productId, "冷泡烏龍", "清爽順口");
        mockMvc.perform(post("/api/v1/copies/" + copyId + "/image-prompt").with(TestUsers.reviewer()))
                .andExpect(status().isForbidden());
    }

    @Test
    @DisplayName("生成文案：依模板呼叫 LLM，存成 GENERATED 第 1 版並自動檢核")
    void generate() throws Exception {
        when(llmClient.chat(contains("撰寫助理"), anyString(), any())).thenReturn("""
                {"title": "冷泡烏龍茶包", "bullets": ["清香", "回甘", "方便"], "description": "最佳的夏日飲品"}""");

        mockMvc.perform(post("/api/v1/copies/generate").with(TestUsers.buyer())
                .contentType(MediaType.APPLICATION_JSON)
                .content("{ \"productId\": %d, \"templateId\": 1 }".formatted(productId)))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.source").value("GENERATED"))
                .andExpect(jsonPath("$.status").value("CHECKED"))
                .andExpect(jsonPath("$.check.summary.hint").value(1));
    }

    @Test
    @DisplayName("檢核時 LLM 回應格式錯誤：回傳 502，文案停在 DRAFT，之後可以重新檢核")
    void llmFailureKeepsDraft() throws Exception {
        when(llmClient.chat(contains("檢核助理"), anyString(), any())).thenReturn("壞掉的回應");

        mockMvc.perform(post("/api/v1/copies/import").with(TestUsers.buyer())
                .contentType(MediaType.APPLICATION_JSON).content("""
                        { "productId": %d, "title": "t", "bullets": ["a", "b", "c"], "description": "d" }
                        """.formatted(productId)))
                .andExpect(status().isBadGateway())
                .andExpect(jsonPath("$.code").value("LLM_BAD_RESPONSE"));

        String list = mockMvc.perform(get("/api/v1/copies?status=DRAFT").with(TestUsers.buyer()))
                .andExpect(jsonPath("$.content[0].status").value("DRAFT"))
                .andReturn().getResponse().getContentAsString();
        int copyId = com.jayway.jsonpath.JsonPath.read(list, "$.content[0].id");

        mockMvc.perform(get("/api/v1/copies/" + copyId).with(TestUsers.buyer()))
                .andExpect(jsonPath("$.check").doesNotExist());

        when(llmClient.chat(contains("檢核助理"), anyString(), any())).thenReturn(NO_FINDINGS);
        mockMvc.perform(post("/api/v1/copies/" + copyId + "/check").with(TestUsers.buyer()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("CHECKED"));
    }

    @Test
    @DisplayName("已檢核的文案不能再檢核（409）；採購人員不能看別人的文案（403）")
    void stateAndOwnership() throws Exception {
        int copyId = CopyTestHelper.importCopy(mockMvc, TestUsers.admin(), productId, "冷泡烏龍", "清爽");

        mockMvc.perform(post("/api/v1/copies/" + copyId + "/check").with(TestUsers.admin()))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.code").value("INVALID_STATE"));
        mockMvc.perform(get("/api/v1/copies/" + copyId).with(TestUsers.buyer()))
                .andExpect(status().isForbidden());
        mockMvc.perform(get("/api/v1/copies/" + copyId).with(TestUsers.reviewer()))
                .andExpect(status().isOk());
    }

    @Test
    @DisplayName("賣點不是三點時回傳 VALIDATION_ERROR")
    void bulletsMustBeThree() throws Exception {
        mockMvc.perform(post("/api/v1/copies/import").with(TestUsers.buyer())
                .contentType(MediaType.APPLICATION_JSON).content("""
                        { "productId": %d, "title": "t", "bullets": ["a"], "description": "d" }
                        """.formatted(productId)))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.details.bullets").value("賣點必須剛好三點"));
    }
}
