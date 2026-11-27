package com.example.copycompliance.copy.dto;

import java.util.List;

/**
 * LLM 生成文案的輸出格式（SPEC 5.3）：{ "title": "...", "bullets": ["...", "...", "..."], "description": "..." }
 */
public record GeneratedCopy(String title, List<String> bullets, String description) {

    /** 驗證：標題與描述不可空白、剛好三點賣點且都不空白、長度不超過資料表限制 */
    public boolean isValid() {
        return title != null && !title.isBlank() && title.length() <= 100
                && description != null && !description.isBlank()
                && bullets != null && bullets.size() == 3
                && bullets.stream().allMatch(b -> b != null && !b.isBlank() && b.length() <= 100);
    }
}
