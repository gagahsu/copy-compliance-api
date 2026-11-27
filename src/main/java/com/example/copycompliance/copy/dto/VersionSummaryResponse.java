package com.example.copycompliance.copy.dto;

/** 版本紀錄的一筆：版本內容與該版本的風險筆數 */
public record VersionSummaryResponse(VersionContent version, RiskSummary summary) {
}
