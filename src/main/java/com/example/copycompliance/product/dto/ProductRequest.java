package com.example.copycompliance.product.dto;

import java.util.List;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

/** 建立或修改商品。驗證規則和前端表單一致（SPEC 前端 4.2 節） */
public record ProductRequest(
        @NotNull(message = "請選擇品類") Long categoryId,
        @NotBlank(message = "請輸入品名") @Size(max = 100, message = "品名最多 100 字") String name,
        @Size(max = 200, message = "規格最多 200 字") String spec,
        String ingredients,
        @Size(max = 50, message = "產地最多 50 字") String origin,
        @NotEmpty(message = "至少輸入 1 點賣點") @Size(max = 5, message = "賣點最多 5 點")
        List<@NotBlank(message = "賣點不可空白") @Size(max = 50, message = "每點賣點最多 50 字") String> sellingPoints,
        @NotBlank(message = "請選擇目標通路") @Size(max = 30, message = "通路最多 30 字") String channel) {
}
