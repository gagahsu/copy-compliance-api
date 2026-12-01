package com.example.copycompliance.copy.dto;

import jakarta.validation.constraints.NotNull;

public record GenerateCopyRequest(
        @NotNull(message = "請選擇商品") Long productId,
        @NotNull(message = "請選擇模板") Long templateId) {
}
