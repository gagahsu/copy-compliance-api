package com.example.copycompliance.category.service;

import java.util.List;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.example.copycompliance.category.dto.CategoryResponse;
import com.example.copycompliance.category.entity.Category;
import com.example.copycompliance.category.repository.CategoryRepository;

/**
 * 品類的商業邏輯。Controller 只負責接收請求，邏輯都放在這裡。
 */
@Service
public class CategoryService {

    private final CategoryRepository categoryRepository;

    /** 建構子注入：Spring 會自動把 CategoryRepository 傳進來 */
    public CategoryService(CategoryRepository categoryRepository) {
        this.categoryRepository = categoryRepository;
    }

    /** 取得所有啟用中的品類 */
    @Transactional(readOnly = true)
    public List<CategoryResponse> findEnabledCategories() {
        List<Category> categories = categoryRepository.findByEnabledTrueOrderByIdAsc();
        return categories.stream()
                .map(CategoryResponse::from)
                .toList();
    }
}
