package com.example.copycompliance.template.dto;

import java.util.List;

import com.example.copycompliance.template.entity.CopyTemplate;

public record TemplateResponse(Long id, Long categoryId, String categoryName, String channel, String templateBody,
        List<String> fewShotExamples, int version, boolean enabled) {

    public static TemplateResponse from(CopyTemplate t) {
        return new TemplateResponse(t.getId(), t.getCategory().getId(), t.getCategory().getName(), t.getChannel(),
                t.getTemplateBody(), List.copyOf(t.getFewShotExamples()), t.getVersion(), t.isEnabled());
    }
}
