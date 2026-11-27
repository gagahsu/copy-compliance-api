package com.example.copycompliance.compliance.dto;

import com.example.copycompliance.compliance.entity.MatchType;
import com.example.copycompliance.compliance.entity.RiskLevel;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

/** 新增或修改規則 */
public record RuleRequest(
        @NotNull(message = "請選擇品類") Long categoryId,
        @NotBlank(message = "請輸入規則代碼") @Size(max = 30, message = "規則代碼最多 30 字") String ruleCode,
        @NotNull(message = "請選擇比對方式") MatchType matchType,
        @NotBlank(message = "請輸入比對內容") @Size(max = 200, message = "比對內容最多 200 字") String pattern,
        @NotNull(message = "請選擇風險等級") RiskLevel riskLevel,
        @NotBlank(message = "請輸入條文依據") @Size(max = 100, message = "條文依據最多 100 字") String legalBasis,
        @NotBlank(message = "請輸入理由") @Size(max = 300, message = "理由最多 300 字") String reason,
        @Size(max = 300, message = "改寫建議最多 300 字") String suggestion,
        boolean enabled) {
}
