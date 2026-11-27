package com.example.copycompliance.category.controller;

import java.util.List;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.example.copycompliance.category.dto.CategoryResponse;
import com.example.copycompliance.category.service.CategoryService;

/**
 * 品類 API。路徑與回傳格式以 docs/SPEC.md 第 7 節為準。
 */
@RestController
@RequestMapping("/api/v1/categories")
public class CategoryController {

    private final CategoryService categoryService;

    public CategoryController(CategoryService categoryService) {
        this.categoryService = categoryService;
    }

    /** GET /api/v1/categories：啟用中的品類 */
    @GetMapping
    public List<CategoryResponse> list() {
        return categoryService.findEnabledCategories();
    }
}
