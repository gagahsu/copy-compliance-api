package com.example.copycompliance.copy.dto;

import com.example.copycompliance.compliance.entity.ComplianceFinding;
import com.example.copycompliance.compliance.entity.Detector;
import com.example.copycompliance.compliance.entity.RiskLevel;

/** 一筆檢核結果。start / end 是 fullText 的 UTF-16 位置，end 不含 */
public record FindingResponse(Long id, String matchedText, int start, int end, RiskLevel riskLevel,
        Detector detector, String legalBasis, String reason, String suggestion) {

    public static FindingResponse from(ComplianceFinding f) {
        return new FindingResponse(f.getId(), f.getMatchedText(), f.getStartPos(), f.getEndPos(), f.getRiskLevel(),
                f.getDetector(), f.getLegalBasis(), f.getReason(), f.getSuggestion());
    }
}
