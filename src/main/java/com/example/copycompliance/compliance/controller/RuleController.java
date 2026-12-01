package com.example.copycompliance.compliance.controller;

import java.io.IOException;
import java.util.List;

import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RequestPart;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import com.example.copycompliance.compliance.dto.RuleImportResult;
import com.example.copycompliance.compliance.dto.RuleRequest;
import com.example.copycompliance.compliance.dto.RuleResponse;
import com.example.copycompliance.compliance.service.RuleService;

import jakarta.validation.Valid;

/** 規則庫 API，只有 ADMIN 可以使用（寫在類別上，整個 Controller 都套用） */
@RestController
@RequestMapping("/api/v1/rules")
@PreAuthorize("hasRole('ADMIN')")
public class RuleController {

    private final RuleService ruleService;

    public RuleController(RuleService ruleService) {
        this.ruleService = ruleService;
    }

    @GetMapping
    public List<RuleResponse> list(@RequestParam(required = false) Long categoryId) {
        return ruleService.list(categoryId);
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public RuleResponse create(@Valid @RequestBody RuleRequest request) {
        return ruleService.create(request);
    }

    @PutMapping("/{id}")
    public RuleResponse update(@PathVariable Long id, @Valid @RequestBody RuleRequest request) {
        return ruleService.update(id, request);
    }

    /** 上傳 CSV（multipart/form-data，欄位名稱 file） */
    @PostMapping(value = "/import", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public RuleImportResult importCsv(@RequestPart("file") MultipartFile file) throws IOException {
        return ruleService.importCsv(file.getInputStream());
    }
}
