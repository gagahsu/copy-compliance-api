package com.example.copycompliance.category.service;

import java.util.List;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.example.copycompliance.category.dto.CategoryRequest;
import com.example.copycompliance.category.dto.CategoryResponse;
import com.example.copycompliance.category.entity.Category;
import com.example.copycompliance.category.repository.CategoryRepository;
import com.example.copycompliance.common.exception.NotFoundException;
import com.example.copycompliance.common.exception.ValidationException;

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

    /** 後台：所有品類（含停用） */
    @Transactional(readOnly = true)
    public List<CategoryResponse> findAllCategories() {
        return categoryRepository.findAllByOrderByIdAsc().stream().map(CategoryResponse::from).toList();
    }

    @Transactional
    public CategoryResponse create(CategoryRequest request) {
        if (categoryRepository.findByCode(request.code()).isPresent()) {
            throw new ValidationException("code", "代碼已存在");
        }
        Category category = new Category(request.code(), request.name().trim(), request.legalSummary(),
                request.brandGuide(), request.imageStyleGuide(), request.imageCheckGuide(), request.enabled());
        return CategoryResponse.from(categoryRepository.save(category));
    }

    @Transactional
    public CategoryResponse update(Long id, CategoryRequest request) {
        Category category = categoryRepository.findById(id)
                .orElseThrow(() -> new NotFoundException("找不到品類 id=" + id));
        categoryRepository.findByCode(request.code())
                .filter(other -> !other.getId().equals(id))
                .ifPresent(other -> {
                    throw new ValidationException("code", "代碼已存在");
                });
        category.update(request.code(), request.name().trim(), request.legalSummary(), request.brandGuide(),
                request.imageStyleGuide(), request.imageCheckGuide(), request.enabled());
        return CategoryResponse.from(category);
    }
}
