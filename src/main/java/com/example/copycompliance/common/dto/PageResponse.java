package com.example.copycompliance.common.dto;

import java.util.List;
import java.util.function.Function;

import org.springframework.data.domain.Page;

/**
 * 分頁回應的統一格式。page 從 0 開始。
 * 不直接回傳 Spring 的 Page 物件，因為它的 JSON 格式會隨版本改變。
 */
public record PageResponse<T>(List<T> content, int page, int size, long totalElements, int totalPages) {

    /** 把 Page&lt;Entity&gt; 轉成 PageResponse&lt;DTO&gt; */
    public static <E, T> PageResponse<T> from(Page<E> page, Function<E, T> mapper) {
        return new PageResponse<>(
                page.getContent().stream().map(mapper).toList(),
                page.getNumber(),
                page.getSize(),
                page.getTotalElements(),
                page.getTotalPages());
    }
}
