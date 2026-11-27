package com.example.copycompliance.product;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.transaction.annotation.Transactional;

import com.example.copycompliance.support.TestUsers;

/**
 * 商品 API 整合測試（H2）。@Transactional：每個測試結束後資料會復原，測試之間互不影響。
 */
@SpringBootTest
@AutoConfigureMockMvc
@Transactional
class ProductApiTest {

    private static final String VALID = """
            { "categoryId": 1, "name": "冷泡烏龍茶包", "spec": "3g x 20 入", "ingredients": "烏龍茶",
              "origin": "台灣南投", "sellingPoints": ["冷水 4 小時即可飲用", "高山茶葉"], "channel": "電商" }
            """;

    @Autowired
    private MockMvc mockMvc;

    @Test
    @DisplayName("BUYER 建立商品後，可以查詢與修改，賣點以 JSON 陣列儲存")
    void createGetUpdate() throws Exception {
        String location = mockMvc.perform(post("/api/v1/products").with(TestUsers.buyer())
                .contentType(MediaType.APPLICATION_JSON).content(VALID))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.sellingPoints[1]").value("高山茶葉"))
                .andExpect(jsonPath("$.categoryName").value("食品"))
                .andExpect(jsonPath("$.createdByName").value("採購小王"))
                .andReturn().getResponse().getContentAsString();
        Integer id = com.jayway.jsonpath.JsonPath.read(location, "$.id");

        mockMvc.perform(put("/api/v1/products/" + id).with(TestUsers.buyer())
                .contentType(MediaType.APPLICATION_JSON).content(VALID.replace("冷泡烏龍茶包", "冷泡綠茶包")))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.name").value("冷泡綠茶包"));

        mockMvc.perform(get("/api/v1/products").with(TestUsers.reviewer()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.content[0].name").value("冷泡綠茶包"))
                .andExpect(jsonPath("$.totalElements").value(1));
    }

    @Test
    @DisplayName("賣點超過 5 點、品名空白時回傳 VALIDATION_ERROR")
    void validation() throws Exception {
        mockMvc.perform(post("/api/v1/products").with(TestUsers.buyer())
                .contentType(MediaType.APPLICATION_JSON).content("""
                        { "categoryId": 1, "name": "", "sellingPoints": ["1","2","3","4","5","6"], "channel": "電商" }
                        """))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code").value("VALIDATION_ERROR"))
                .andExpect(jsonPath("$.details.name").exists())
                .andExpect(jsonPath("$.details.sellingPoints").value("賣點最多 5 點"));
    }

    @Test
    @DisplayName("品類不存在時回傳 VALIDATION_ERROR")
    void unknownCategory() throws Exception {
        mockMvc.perform(post("/api/v1/products").with(TestUsers.buyer())
                .contentType(MediaType.APPLICATION_JSON).content(VALID.replace("\"categoryId\": 1", "\"categoryId\": 999")))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.details.categoryId").value("品類不存在或已停用"));
    }

    @Test
    @DisplayName("REVIEWER 不能建立商品（403）")
    void reviewerForbidden() throws Exception {
        mockMvc.perform(post("/api/v1/products").with(TestUsers.reviewer())
                .contentType(MediaType.APPLICATION_JSON).content(VALID))
                .andExpect(status().isForbidden())
                .andExpect(jsonPath("$.code").value("FORBIDDEN"));
    }

    @Test
    @DisplayName("商品不存在回傳 404")
    void notFound() throws Exception {
        mockMvc.perform(get("/api/v1/products/999").with(TestUsers.buyer()))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.code").value("NOT_FOUND"));
    }
}
