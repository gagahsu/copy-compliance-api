package com.example.copycompliance.copy.dto;

import java.util.List;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

/** 匯入廠商現成文案 */
public record ImportCopyRequest(
        @NotNull(message = "請選擇商品") Long productId,
        @NotBlank(message = "請輸入標題") @Size(max = 100, message = "標題最多 100 字") String title,
        @NotNull(message = "請輸入賣點") @Size(min = 3, max = 3, message = "賣點必須剛好三點")
        List<@NotBlank(message = "賣點不可空白") @Size(max = 100, message = "每點賣點最多 100 字") String> bullets,
        @NotBlank(message = "請輸入描述") String description) {
}
