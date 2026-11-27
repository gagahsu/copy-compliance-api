package com.example.copycompliance.copy.dto;

import java.util.List;

/** 檢核結果：摘要、能否送審、各筆結果 */
public record CheckResult(RiskSummary summary, boolean submittable, List<FindingResponse> findings) {
}
