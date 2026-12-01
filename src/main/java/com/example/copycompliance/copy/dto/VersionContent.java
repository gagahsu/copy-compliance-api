package com.example.copycompliance.copy.dto;

import java.time.LocalDateTime;
import java.util.List;

import com.example.copycompliance.copy.entity.CopyVersion;

/** 版本內容。fullText 由後端組好，前端標色直接使用；imagePrompt 還沒產生時為 null */
public record VersionContent(int versionNo, String title, List<String> bullets, String description, String fullText,
        String imagePrompt, LocalDateTime createdAt) {

    public static VersionContent from(CopyVersion v) {
        return new VersionContent(v.getVersionNo(), v.getTitle(), List.copyOf(v.getBullets()), v.getDescription(),
                v.fullText(), v.getImagePrompt(), v.getCreatedAt());
    }
}
