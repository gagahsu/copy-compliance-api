package com.example.copycompliance.category;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.when;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import com.example.copycompliance.category.dto.CategoryResponse;
import com.example.copycompliance.category.entity.Category;
import com.example.copycompliance.category.repository.CategoryRepository;
import com.example.copycompliance.category.service.CategoryService;

/**
 * Service 單元測試：不啟動 Spring，也不連資料庫。
 * 用 Mockito 做一個「假的」Repository，只測 Service 自己的邏輯。
 */
@ExtendWith(MockitoExtension.class)
class CategoryServiceTest {

    @Mock
    private CategoryRepository categoryRepository;

    @InjectMocks
    private CategoryService categoryService;

    @Test
    @DisplayName("把 Entity 轉成 DTO")
    void convertsEntityToDto() {
        Category food = new Category("FOOD", "食品", "法規摘要", "品牌規範", "圖片風格", "圖片檢核", true);
        when(categoryRepository.findByEnabledTrueOrderByIdAsc()).thenReturn(List.of(food));

        List<CategoryResponse> result = categoryService.findEnabledCategories();

        assertThat(result).hasSize(1);
        assertThat(result.get(0).code()).isEqualTo("FOOD");
        assertThat(result.get(0).name()).isEqualTo("食品");
        assertThat(result.get(0).legalSummary()).isEqualTo("法規摘要");
    }

    @Test
    @DisplayName("沒有品類時回傳空清單")
    void returnsEmptyListWhenNoCategory() {
        when(categoryRepository.findByEnabledTrueOrderByIdAsc()).thenReturn(List.of());

        List<CategoryResponse> result = categoryService.findEnabledCategories();

        assertThat(result).isEmpty();
    }
}
