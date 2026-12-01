package com.example.copycompliance.copy.dto;

import java.util.List;

import com.example.copycompliance.copy.entity.CopySource;
import com.example.copycompliance.copy.entity.CopyStatus;

/**
 * GET /copies/{id} 的回應（SPEC 7.3）。
 * check 在狀態 DRAFT 時為 null：代表最新版本還沒檢核完成。
 */
public record CopyDetailResponse(Long id, Long productId, String productName, CopySource source, CopyStatus status,
        VersionContent currentVersion, CheckResult check, List<ReviewLogResponse> reviewLogs) {
}
