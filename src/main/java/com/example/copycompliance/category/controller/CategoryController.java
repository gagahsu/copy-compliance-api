package com.example.copycompliance.category.controller;

import java.util.List;

import org.springframework.http.HttpStatus;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import com.example.copycompliance.category.dto.CategoryRequest;
import com.example.copycompliance.category.dto.CategoryResponse;
import com.example.copycompliance.category.service.CategoryService;

import jakarta.validation.Valid;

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

    /** GET /api/v1/categories/all：後台用，包含停用的品類 */
    @GetMapping("/all")
    @PreAuthorize("hasRole('ADMIN')")
    public List<CategoryResponse> listAll() {
        return categoryService.findAllCategories();
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    @PreAuthorize("hasRole('ADMIN')")
    public CategoryResponse create(@Valid @RequestBody CategoryRequest request) {
        return categoryService.create(request);
    }

    @PutMapping("/{id}")
    @PreAuthorize("hasRole('ADMIN')")
    public CategoryResponse update(@PathVariable Long id, @Valid @RequestBody CategoryRequest request) {
        return categoryService.update(id, request);
    }
}
