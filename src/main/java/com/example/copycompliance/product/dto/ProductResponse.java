package com.example.copycompliance.product.dto;

import java.time.LocalDateTime;
import java.util.List;

import com.example.copycompliance.product.entity.Product;

public record ProductResponse(
        Long id,
        Long categoryId,
        String categoryName,
        String name,
        String spec,
        String ingredients,
        String origin,
        List<String> sellingPoints,
        String channel,
        String createdByName,
        LocalDateTime createdAt,
        LocalDateTime updatedAt) {

    public static ProductResponse from(Product p) {
        return new ProductResponse(p.getId(), p.getCategory().getId(), p.getCategory().getName(), p.getName(),
                p.getSpec(), p.getIngredients(), p.getOrigin(), List.copyOf(p.getSellingPoints()), p.getChannel(),
                p.getCreatedBy().getName(), p.getCreatedAt(), p.getUpdatedAt());
    }
}
