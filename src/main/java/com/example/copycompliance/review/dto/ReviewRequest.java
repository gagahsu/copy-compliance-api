package com.example.copycompliance.review.dto;

import com.example.copycompliance.review.entity.ReviewAction;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

/** 核准或退回。退回時 comment 必填（由 Service 檢查，因為要看 action 決定） */
public record ReviewRequest(
        @NotNull(message = "請選擇核准或退回") ReviewAction action,
        @Size(max = 500, message = "理由最多 500 字") String comment) {
}
