package com.example.copycompliance.compliance.service;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;
import java.util.regex.PatternSyntaxException;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.example.copycompliance.category.entity.Category;
import com.example.copycompliance.category.repository.CategoryRepository;
import com.example.copycompliance.common.exception.NotFoundException;
import com.example.copycompliance.common.exception.ValidationException;
import com.example.copycompliance.compliance.dto.RuleImportResult;
import com.example.copycompliance.compliance.dto.RuleRequest;
import com.example.copycompliance.compliance.dto.RuleResponse;
import com.example.copycompliance.compliance.entity.ComplianceRule;
import com.example.copycompliance.compliance.entity.MatchType;
import com.example.copycompliance.compliance.entity.RiskLevel;
import com.example.copycompliance.compliance.repository.ComplianceRuleRepository;

/** 規則庫維護與 CSV 匯入 */
@Service
public class RuleService {

    /** CSV 欄位順序（SPEC 第 8 節） */
    static final String CSV_HEADER = "rule_code,category_code,match_type,pattern,risk_level,legal_basis,reason,suggestion";

    private final ComplianceRuleRepository ruleRepository;
    private final CategoryRepository categoryRepository;

    public RuleService(ComplianceRuleRepository ruleRepository, CategoryRepository categoryRepository) {
        this.ruleRepository = ruleRepository;
        this.categoryRepository = categoryRepository;
    }

    @Transactional(readOnly = true)
    public List<RuleResponse> list(Long categoryId) {
        List<ComplianceRule> rules = categoryId == null
                ? ruleRepository.findAllByOrderByRuleCodeAsc()
                : ruleRepository.findByCategoryIdOrderByRuleCodeAsc(categoryId);
        return rules.stream().map(RuleResponse::from).toList();
    }

    @Transactional
    public RuleResponse create(RuleRequest r) {
        if (ruleRepository.findByRuleCode(r.ruleCode()).isPresent()) {
            throw new ValidationException("ruleCode", "規則代碼已存在");
        }
        ComplianceRule rule = new ComplianceRule(findCategory(r.categoryId()), r.ruleCode().trim());
        apply(rule, r);
        return RuleResponse.from(ruleRepository.save(rule));
    }

    @Transactional
    public RuleResponse update(Long id, RuleRequest r) {
        ComplianceRule rule = ruleRepository.findById(id).orElseThrow(() -> new NotFoundException("找不到規則 id=" + id));
        apply(rule, r);
        return RuleResponse.from(rule);
    }

    /**
     * CSV 批次匯入。第一行必須是標題列。rule_code 已存在就更新，不存在就新增。
     * 有問題的那一行會略過並記錄原因，不影響其他行。
     */
    @Transactional
    public RuleImportResult importCsv(InputStream input) throws IOException {
        BufferedReader reader = new BufferedReader(new InputStreamReader(input, StandardCharsets.UTF_8));
        String header = reader.readLine();
        if (header == null || !header.replace("﻿", "").trim().equalsIgnoreCase(CSV_HEADER)) {
            throw new ValidationException("file", "第一行必須是標題列：" + CSV_HEADER);
        }
        int success = 0;
        List<RuleImportResult.Failure> failures = new ArrayList<>();
        String line;
        int lineNo = 1;
        while ((line = reader.readLine()) != null) {
            lineNo++;
            if (line.isBlank()) {
                continue;
            }
            try {
                importRow(CsvParser.parseLine(line));
                success++;
            } catch (ValidationException ex) {
                failures.add(new RuleImportResult.Failure(lineNo, ex.getMessage()));
            }
        }
        return new RuleImportResult(success, failures.size(), failures);
    }

    private void importRow(List<String> f) {
        if (f.size() != 8) {
            throw new ValidationException("file", "欄位數應為 8，實際為 " + f.size());
        }
        Category category = categoryRepository.findByCode(f.get(1))
                .orElseThrow(() -> new ValidationException("file", "品類代碼不存在：" + f.get(1)));
        MatchType matchType = parseEnum(MatchType.class, f.get(2), "match_type");
        RiskLevel riskLevel = parseEnum(RiskLevel.class, f.get(4), "risk_level");
        if (f.get(0).isEmpty() || f.get(3).isEmpty() || f.get(5).isEmpty() || f.get(6).isEmpty()) {
            throw new ValidationException("file", "rule_code、pattern、legal_basis、reason 不可空白");
        }
        RuleRequest request = new RuleRequest(category.getId(), f.get(0), matchType, f.get(3), riskLevel, f.get(5),
                f.get(6), f.get(7).isEmpty() ? null : f.get(7), true);
        // 已存在就更新；不存在就建立新的（先填好內容再儲存）
        ComplianceRule rule = ruleRepository.findByRuleCode(f.get(0))
                .orElseGet(() -> new ComplianceRule(category, f.get(0)));
        apply(rule, request);
        ruleRepository.save(rule);
    }

    private void apply(ComplianceRule rule, RuleRequest r) {
        validatePattern(r.matchType(), r.pattern());
        rule.update(findCategory(r.categoryId()), r.matchType(), r.pattern(), r.riskLevel(), r.legalBasis(),
                r.reason(), r.suggestion(), r.enabled());
    }

    /** REGEX 先試著編譯，寫錯就不讓它存進資料庫 */
    private void validatePattern(MatchType type, String pattern) {
        if (type == MatchType.REGEX) {
            try {
                Pattern.compile(pattern);
            } catch (PatternSyntaxException ex) {
                throw new ValidationException("pattern", "正規表示式格式錯誤：" + pattern);
            }
        }
    }

    private static <E extends Enum<E>> E parseEnum(Class<E> type, String value, String field) {
        try {
            return Enum.valueOf(type, value.trim().toUpperCase());
        } catch (IllegalArgumentException ex) {
            throw new ValidationException("file", field + " 不合法：" + value);
        }
    }

    private Category findCategory(Long id) {
        return categoryRepository.findById(id).orElseThrow(() -> new ValidationException("categoryId", "品類不存在"));
    }
}
