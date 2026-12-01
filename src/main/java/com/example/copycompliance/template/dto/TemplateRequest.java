package com.example.copycompliance.template.dto;

import java.util.List;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public record TemplateRequest(
        @NotNull(message = "請選擇品類") Long categoryId,
        @NotBlank(message = "請輸入通路") @Size(max = 30, message = "通路最多 30 字") String channel,
        @NotBlank(message = "請輸入模板內容") String templateBody,
        @NotNull(message = "請提供範例文案") @Size(max = 3, message = "範例文案最多 3 篇")
        List<@NotBlank(message = "範例文案不可空白") String> fewShotExamples,
        boolean enabled) {
}
