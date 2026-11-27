package com.example.copycompliance.copy.dto;

import java.time.LocalDateTime;

import com.example.copycompliance.review.entity.ReviewAction;
import com.example.copycompliance.review.entity.ReviewLog;

public record ReviewLogResponse(Long id, String reviewerName, ReviewAction action, String comment,
        LocalDateTime createdAt) {

    public static ReviewLogResponse from(ReviewLog log) {
        return new ReviewLogResponse(log.getId(), log.getReviewer().getName(), log.getAction(), log.getComment(),
                log.getCreatedAt());
    }
}
