package com.example.copycompliance.compliance.service;

import java.util.List;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import com.example.copycompliance.compliance.engine.ComplianceEngine;
import com.example.copycompliance.compliance.engine.Detection;
import com.example.copycompliance.compliance.entity.ComplianceRule;

/**
 * 把「規則比對層」與「語意判斷層」串起來，交給檢核引擎合併。
 * 這個類別不碰資料庫：規則由呼叫端查好傳入，結果由呼叫端儲存。
 * 這樣呼叫 LLM（可能要等十幾秒）時，就不會一直佔用資料庫連線。
 */
@Component
public class ComplianceChecker {

    private final ComplianceEngine engine;
    private final SemanticChecker semanticChecker;
    private final boolean semanticEnabled;

    public ComplianceChecker(ComplianceEngine engine, SemanticChecker semanticChecker,
            @Value("${app.compliance.semantic-check-enabled:true}") boolean semanticEnabled) {
        this.engine = engine;
        this.semanticChecker = semanticChecker;
        this.semanticEnabled = semanticEnabled;
    }

    public List<Detection> check(String fullText, String categoryName, String legalSummary, List<ComplianceRule> rules) {
        List<Detection> semantic = List.of();
        if (semanticEnabled) {
            List<Detection> ruleHits = engine.matchRules(fullText, rules);
            semantic = semanticChecker.check(fullText, categoryName, legalSummary, ruleHits);
        }
        return engine.check(fullText, rules, semantic);
    }
}
