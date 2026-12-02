package com.example.copycompliance.category;

import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import com.example.copycompliance.auth.config.SecurityConfig;
import com.example.copycompliance.category.controller.CategoryController;
import com.example.copycompliance.category.dto.CategoryResponse;
import com.example.copycompliance.category.service.CategoryService;
import com.example.copycompliance.support.TestUsers;

/**
 * Controller 測試：只啟動 Web 層，用 MockMvc 模擬發出 HTTP 請求。
 * Service 用 @MockitoBean 換成假的，所以不會碰到資料庫。
 */
@WebMvcTest(CategoryController.class)
@Import(SecurityConfig.class) // 載入登入與權限設定，測試才會和正式環境一樣檢查 token
class CategoryControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private CategoryService categoryService;

    @Test
    @DisplayName("GET /api/v1/categories 回傳 JSON 陣列")
    void listReturnsJsonArray() throws Exception {
        CategoryResponse food = new CategoryResponse(1L, "FOOD", "食品", "法規摘要", "品牌規範", "圖片風格", "圖片檢核", true);
        when(categoryService.findEnabledCategories()).thenReturn(List.of(food));

        mockMvc.perform(get("/api/v1/categories").with(TestUsers.buyer()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.length()").value(1))
                .andExpect(jsonPath("$[0].id").value(1))
                .andExpect(jsonPath("$[0].code").value("FOOD"))
                .andExpect(jsonPath("$[0].name").value("食品"))
                .andExpect(jsonPath("$[0].legalSummary").value("法規摘要"))
                .andExpect(jsonPath("$[0].enabled").value(true));
    }

    @Test
    @DisplayName("沒有帶 token 回傳 401 與統一錯誤格式")
    void listWithoutTokenReturns401() throws Exception {
        mockMvc.perform(get("/api/v1/categories"))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.code").value("UNAUTHORIZED"));
    }
}
