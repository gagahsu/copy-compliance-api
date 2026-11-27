package com.example.copycompliance.compliance.dto;

import com.example.copycompliance.compliance.entity.ComplianceRule;
import com.example.copycompliance.compliance.entity.MatchType;
import com.example.copycompliance.compliance.entity.RiskLevel;

public record RuleResponse(Long id, Long categoryId, String categoryCode, String ruleCode, MatchType matchType,
        String pattern, RiskLevel riskLevel, String legalBasis, String reason, String suggestion, boolean enabled) {

    public static RuleResponse from(ComplianceRule r) {
        return new RuleResponse(r.getId(), r.getCategory().getId(), r.getCategory().getCode(), r.getRuleCode(),
                r.getMatchType(), r.getPattern(), r.getRiskLevel(), r.getLegalBasis(), r.getReason(),
                r.getSuggestion(), r.isEnabled());
    }
}
