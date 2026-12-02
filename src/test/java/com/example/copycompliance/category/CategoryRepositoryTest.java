package com.example.copycompliance.category;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;

import com.example.copycompliance.category.entity.Category;
import com.example.copycompliance.category.repository.CategoryRepository;

/**
 * Repository 測試：只啟動 JPA 相關元件，連到記憶體資料庫 H2。
 * Flyway 會先執行 db/migration 的 SQL，所以種子資料「食品」已經在資料庫裡。
 */
@DataJpaTest
class CategoryRepositoryTest {

    @Autowired
    private CategoryRepository categoryRepository;

    @Test
    @DisplayName("種子資料包含食品品類")
    void seedDataContainsFood() {
        List<Category> categories = categoryRepository.findByEnabledTrueOrderByIdAsc();

        assertThat(categories)
                .extracting(Category::getCode)
                .contains("FOOD");
    }

    @Test
    @DisplayName("停用的品類不會被查出來")
    void disabledCategoryIsNotReturned() {
        categoryRepository.save(new Category("TEST_OFF", "停用品類", null, null, null, null, false));

        List<Category> categories = categoryRepository.findByEnabledTrueOrderByIdAsc();

        assertThat(categories)
                .extracting(Category::getCode)
                .doesNotContain("TEST_OFF");
    }
}
