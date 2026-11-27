package com.example.copycompliance.template.service;

import java.util.List;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.example.copycompliance.category.entity.Category;
import com.example.copycompliance.category.repository.CategoryRepository;
import com.example.copycompliance.common.exception.NotFoundException;
import com.example.copycompliance.common.exception.ValidationException;
import com.example.copycompliance.template.dto.TemplateRequest;
import com.example.copycompliance.template.dto.TemplateResponse;
import com.example.copycompliance.template.entity.CopyTemplate;
import com.example.copycompliance.template.repository.CopyTemplateRepository;

@Service
public class TemplateService {

    private final CopyTemplateRepository templateRepository;
    private final CategoryRepository categoryRepository;

    public TemplateService(CopyTemplateRepository templateRepository, CategoryRepository categoryRepository) {
        this.templateRepository = templateRepository;
        this.categoryRepository = categoryRepository;
    }

    @Transactional(readOnly = true)
    public List<TemplateResponse> list(Long categoryId) {
        List<CopyTemplate> templates = categoryId == null
                ? templateRepository.findAllByOrderByIdAsc()
                : templateRepository.findByCategoryIdOrderByIdAsc(categoryId);
        return templates.stream().map(TemplateResponse::from).toList();
    }

    @Transactional
    public TemplateResponse create(TemplateRequest request) {
        CopyTemplate template = new CopyTemplate(findCategory(request.categoryId()));
        apply(template, request);
        return TemplateResponse.from(templateRepository.save(template));
    }

    @Transactional
    public TemplateResponse update(Long id, TemplateRequest request) {
        CopyTemplate template = findTemplate(id);
        apply(template, request);
        return TemplateResponse.from(template);
    }

    @Transactional(readOnly = true)
    public CopyTemplate findTemplate(Long id) {
        return templateRepository.findById(id).orElseThrow(() -> new NotFoundException("找不到模板 id=" + id));
    }

    private void apply(CopyTemplate template, TemplateRequest r) {
        template.update(findCategory(r.categoryId()), r.channel().trim(), r.templateBody(), r.fewShotExamples(),
                r.enabled());
    }

    private Category findCategory(Long categoryId) {
        return categoryRepository.findById(categoryId)
                .orElseThrow(() -> new ValidationException("categoryId", "品類不存在"));
    }
}
