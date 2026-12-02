package com.example.copycompliance.category.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

/** 後台新增或修改品類 */
public record CategoryRequest(
        @NotBlank(message = "請輸入代碼")
        @Pattern(regexp = "[A-Z][A-Z0-9_]{1,29}", message = "代碼只能用大寫英文、數字與底線，例如 COSMETIC")
        String code,
        @NotBlank(message = "請輸入名稱") @Size(max = 50, message = "名稱最多 50 字") String name,
        String legalSummary,
        String brandGuide,
        String imageStyleGuide,
        String imageCheckGuide,
        boolean enabled) {
}
