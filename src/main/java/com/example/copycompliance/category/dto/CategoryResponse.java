package com.example.copycompliance.category.dto;

import com.example.copycompliance.category.entity.Category;

/**
 * 回傳給前端的品類資料。
 * Entity 不直接回傳給前端，一律轉成 DTO，才能控制哪些欄位要公開。
 */
public record CategoryResponse(
        Long id,
        String code,
        String name,
        String legalSummary,
        String brandGuide,
        String imageStyleGuide,
        String imageCheckGuide,
        boolean enabled) {

    /** 把 Entity 轉成 DTO */
    public static CategoryResponse from(Category category) {
        return new CategoryResponse(
                category.getId(),
                category.getCode(),
                category.getName(),
                category.getLegalSummary(),
                category.getBrandGuide(),
                category.getImageStyleGuide(),
                category.getImageCheckGuide(),
                category.isEnabled());
    }
}
