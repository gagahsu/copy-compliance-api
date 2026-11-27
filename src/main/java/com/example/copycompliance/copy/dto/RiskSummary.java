package com.example.copycompliance.copy.dto;

import java.util.List;

import com.example.copycompliance.compliance.entity.ComplianceFinding;
import com.example.copycompliance.compliance.entity.RiskLevel;

/** 高 / 中 / 提示各幾筆 */
public record RiskSummary(long high, long medium, long hint) {

    public static final RiskSummary EMPTY = new RiskSummary(0, 0, 0);

    public static RiskSummary of(List<ComplianceFinding> findings) {
        return new RiskSummary(count(findings, RiskLevel.HIGH), count(findings, RiskLevel.MEDIUM),
                count(findings, RiskLevel.HINT));
    }

    private static long count(List<ComplianceFinding> findings, RiskLevel level) {
        return findings.stream().filter(f -> f.getRiskLevel() == level).count();
    }
}
