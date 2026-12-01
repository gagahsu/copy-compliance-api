package com.example.copycompliance.copy.dto;

import java.time.LocalDateTime;

import com.example.copycompliance.copy.entity.CopySource;
import com.example.copycompliance.copy.entity.CopyStatus;

/** 文案列表的一列 */
public record CopySummaryResponse(Long id, Long productId, String productName, CopySource source, CopyStatus status,
        int currentVersion, String title, String createdByName, LocalDateTime updatedAt, RiskSummary summary) {
}
