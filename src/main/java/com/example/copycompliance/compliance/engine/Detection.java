package com.example.copycompliance.compliance.engine;

import com.example.copycompliance.compliance.entity.Detector;
import com.example.copycompliance.compliance.entity.RiskLevel;

/**
 * 一筆偵測結果。start、end 是「原文」中的位置（end 不含），matchedText 是原文片段。
 *
 * @param ruleId 規則層的規則 id；語意判斷層為 null
 */
public record Detection(
        Long ruleId,
        Detector detector,
        String matchedText,
        int start,
        int end,
        RiskLevel riskLevel,
        String legalBasis,
        String reason,
        String suggestion) {

    public int length() {
        return end - start;
    }

    /** 兩個範圍是否有重疊 */
    public boolean overlaps(Detection other) {
        return start < other.end && other.start < end;
    }

    /** 這個範圍是否完整包住另一個範圍 */
    public boolean covers(Detection other) {
        return start <= other.start && other.end <= end;
    }
}
