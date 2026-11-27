package com.example.copycompliance.support;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

import com.jayway.jsonpath.JsonPath;

/** 整合測試共用：建立商品、匯入文案 */
public final class CopyTestHelper {

    private CopyTestHelper() {
    }

    public static int createProduct(MockMvc mockMvc, RequestPostProcessor user) throws Exception {
        String body = mockMvc.perform(post("/api/v1/products").with(user)
                .contentType(MediaType.APPLICATION_JSON).content("""
                        { "categoryId": 1, "name": "冷泡烏龍茶包", "sellingPoints": ["冷泡 4 小時"], "channel": "電商" }
                        """))
                .andExpect(status().isCreated())
                .andReturn().getResponse().getContentAsString();
        return JsonPath.read(body, "$.id");
    }

    /** 匯入文案，回傳 copy id。bullets 固定三點 */
    public static int importCopy(MockMvc mockMvc, RequestPostProcessor user, int productId, String title,
            String description) throws Exception {
        String body = mockMvc.perform(post("/api/v1/copies/import").with(user)
                .contentType(MediaType.APPLICATION_JSON).content("""
                        { "productId": %d, "title": "%s", "bullets": ["清香回甘", "冷熱皆宜", "方便攜帶"],
                          "description": "%s" }
                        """.formatted(productId, title, description)))
                .andExpect(status().isCreated())
                .andReturn().getResponse().getContentAsString();
        return JsonPath.read(body, "$.id");
    }
}
