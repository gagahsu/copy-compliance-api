package com.example.copycompliance.copy.dto;

import com.example.copycompliance.compliance.entity.ComplianceFinding;
import com.example.copycompliance.compliance.entity.Detector;
import com.example.copycompliance.compliance.entity.FindingSource;
import com.example.copycompliance.compliance.entity.RiskLevel;

/**
 * 一筆檢核結果。end 不含。
 * start / end 的意思依 source 而定：TEXT 是 fullText 的 UTF-16 位置、IMAGE_TEXT 是 imageText 的位置、
 * IMAGE_ELEMENT 沒有位置（0）。
 */
public record FindingResponse(Long id, String matchedText, int start, int end, RiskLevel riskLevel,
        FindingSource source, Detector detector, String legalBasis, String reason, String suggestion) {

    public static FindingResponse from(ComplianceFinding f) {
        return new FindingResponse(f.getId(), f.getMatchedText(), f.getStartPos(), f.getEndPos(), f.getRiskLevel(),
                f.getSource(), f.getDetector(), f.getLegalBasis(), f.getReason(), f.getSuggestion());
    }
}
