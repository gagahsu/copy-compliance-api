package com.example.copycompliance.admin;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.multipart;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.nio.charset.StandardCharsets;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockMultipartFile;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import com.example.copycompliance.llm.LlmClient;
import com.example.copycompliance.support.TestUsers;
import com.jayway.jsonpath.JsonPath;

/**
 * 後台維護。最重要的一個測試是「品類通用」（SPEC 第 10 節）：
 * 只透過 API 新增品類與規則，不改任何程式，就能完成一次檢核。
 */
@SpringBootTest
@AutoConfigureMockMvc
class AdminApiTest {

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private LlmClient llmClient;

    private int postJson(String url, String json) throws Exception {
        String body = mockMvc.perform(post(url).with(TestUsers.admin())
                .contentType(MediaType.APPLICATION_JSON).content(json))
                .andExpect(status().isCreated())
                .andReturn().getResponse().getContentAsString();
        return JsonPath.read(body, "$.id");
    }

    @Test
    @DisplayName("品類通用：新增化粧品品類與規則後，不改程式就能檢核")
    void newCategoryWithoutCodeChange() throws Exception {
        when(llmClient.chat(anyString(), anyString(), any())).thenReturn("{\"findings\": []}");

        int categoryId = postJson("/api/v1/categories", """
                { "code": "COSMETIC", "name": "化粧品", "legalSummary": "化粧品衛生安全管理法第 10 條", "enabled": true }
                """);
        postJson("/api/v1/rules", """
                { "categoryId": %d, "ruleCode": "CS-MED-001", "matchType": "KEYWORD", "pattern": "消除痘痘",
                  "riskLevel": "HIGH", "legalBasis": "化粧品衛生安全管理法第 10 條", "reason": "宣稱醫療效能",
                  "suggestion": "改為「讓肌膚看起來清爽」", "enabled": true }
                """.formatted(categoryId));
        int productId = postJson("/api/v1/products", """
                { "categoryId": %d, "name": "清爽洗面乳", "sellingPoints": ["溫和"], "channel": "電商" }
                """.formatted(categoryId));
        int copyId = postJson("/api/v1/copies/import", """
                { "productId": %d, "title": "清爽洗面乳", "bullets": ["溫和", "清爽", "好沖洗"], "description": "幫你消除痘痘" }
                """.formatted(productId));

        mockMvc.perform(get("/api/v1/copies/" + copyId).with(TestUsers.admin()))
                .andExpect(jsonPath("$.check.findings[0].matchedText").value("消除痘痘"))
                .andExpect(jsonPath("$.check.findings[0].legalBasis").value("化粧品衛生安全管理法第 10 條"));

        mockMvc.perform(get("/api/v1/categories").with(TestUsers.buyer()))
                .andExpect(jsonPath("$[?(@.code == 'COSMETIC')].name").value("化粧品"));
    }

    @Test
    @DisplayName("CSV 匯入：成功的寫入，失敗的回報行號與原因")
    void importCsv() throws Exception {
        String csv = """
                rule_code,category_code,match_type,pattern,risk_level,legal_basis,reason,suggestion
                FD-CSV-001,FOOD,KEYWORD,神奇功效,MEDIUM,準則第 4 條,誇張用語,"改為「風味獨特」"
                FD-CSV-002,FOOD,REGEX,(壞掉的,HIGH,準則第 5 條,regex 寫錯,
                FD-CSV-003,NOPE,KEYWORD,x,HIGH,準則,不存在的品類,
                """;
        MockMultipartFile file = new MockMultipartFile("file", "rules.csv", "text/csv",
                csv.getBytes(StandardCharsets.UTF_8));

        mockMvc.perform(multipart("/api/v1/rules/import").file(file).with(TestUsers.admin()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.successCount").value(1))
                .andExpect(jsonPath("$.failureCount").value(2))
                .andExpect(jsonPath("$.failures[0].line").value(3))
                .andExpect(jsonPath("$.failures[1].reason").value("品類代碼不存在：NOPE"));

        mockMvc.perform(get("/api/v1/rules?categoryId=1").with(TestUsers.admin()))
                .andExpect(jsonPath("$[?(@.ruleCode == 'FD-CSV-001')].suggestion").value("改為「風味獨特」"));
    }

    @Test
    @DisplayName("規則的 regex 寫錯時不能儲存；非 ADMIN 不能使用規則 API")
    void ruleValidationAndPermission() throws Exception {
        mockMvc.perform(post("/api/v1/rules").with(TestUsers.admin()).contentType(MediaType.APPLICATION_JSON)
                .content("""
                        { "categoryId": 1, "ruleCode": "FD-BAD-001", "matchType": "REGEX", "pattern": "(abc",
                          "riskLevel": "HIGH", "legalBasis": "x", "reason": "x", "enabled": true }
                        """))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.details.pattern").exists());
        mockMvc.perform(get("/api/v1/rules").with(TestUsers.buyer()))
                .andExpect(status().isForbidden());
    }

    @Test
    @DisplayName("品類代碼重複回傳 VALIDATION_ERROR；後台可以看到停用的品類")
    void categoryValidation() throws Exception {
        mockMvc.perform(post("/api/v1/categories").with(TestUsers.admin()).contentType(MediaType.APPLICATION_JSON)
                .content("{ \"code\": \"FOOD\", \"name\": \"重複\", \"enabled\": true }"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.details.code").value("代碼已存在"));
        mockMvc.perform(get("/api/v1/categories/all").with(TestUsers.admin()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$[0].code").value("FOOD"));
    }
}
