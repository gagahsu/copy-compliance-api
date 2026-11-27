package com.example.copycompliance.compliance.engine;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.regex.PatternSyntaxException;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

import com.example.copycompliance.compliance.entity.ComplianceRule;
import com.example.copycompliance.compliance.entity.Detector;
import com.example.copycompliance.compliance.entity.MatchType;
import com.example.copycompliance.compliance.entity.RiskLevel;

/**
 * 檢核引擎（SPEC 第 5.1 節）。
 *
 * 這個類別不連資料庫、不呼叫 LLM：規則由呼叫端查好傳進來，語意判斷層的結果也由呼叫端傳進來。
 * 所以可以用單元測試完整驗證所有邏輯。
 *
 * 規則層比對的是「正規化後的文字」，命中後立刻用對照表換回原文位置；
 * 語意判斷層本來就是用原文找位置。之後的合併與白名單都在原文位置上進行。
 */
@Component
public class ComplianceEngine {

    private static final Logger log = LoggerFactory.getLogger(ComplianceEngine.class);

    private final TextNormalizer normalizer = new TextNormalizer();

    /**
     * @param fullText           檢核全文（原文）
     * @param rules              該品類啟用中的規則（含 ALLOW 白名單）
     * @param semanticDetections 語意判斷層的結果（沒有就傳空清單）
     * @return 最終結果，依出現位置排序，彼此不重疊
     */
    public List<Detection> check(String fullText, List<ComplianceRule> rules, List<Detection> semanticDetections) {
        List<Detection> ruleHits = matchRules(fullText, rules);

        List<Detection> allowHits = ruleHits.stream().filter(d -> d.riskLevel() == RiskLevel.ALLOW).toList();
        List<Detection> candidates = new ArrayList<>();
        ruleHits.stream().filter(d -> d.riskLevel() != RiskLevel.ALLOW).forEach(candidates::add);
        candidates.addAll(semanticDetections);

        List<Detection> merged = merge(candidates);
        return removeWhitelisted(merged, allowHits);
    }

    /** 規則比對層：回傳所有命中（含 ALLOW），位置已換算成原文位置 */
    public List<Detection> matchRules(String fullText, List<ComplianceRule> rules) {
        NormalizedText normalized = normalizer.normalize(fullText);
        List<Detection> hits = new ArrayList<>();
        for (ComplianceRule rule : rules) {
            Pattern pattern = toPattern(rule);
            if (pattern == null) {
                continue;
            }
            Matcher matcher = pattern.matcher(normalized.text());
            while (matcher.find()) {
                if (matcher.end() == matcher.start()) {
                    continue; // 忽略長度為 0 的命中（寫壞的 regex）
                }
                int start = normalized.originalStart(matcher.start());
                int end = normalized.originalEnd(matcher.end());
                hits.add(new Detection(rule.getId(), Detector.RULE, fullText.substring(start, end), start, end,
                        rule.getRiskLevel(), rule.getLegalBasis(), rule.getReason(), rule.getSuggestion()));
            }
        }
        return hits;
    }

    /** KEYWORD 轉成「完全照字面比對」的 Pattern；REGEX 直接編譯。寫錯的 regex 記 log 後略過 */
    private Pattern toPattern(ComplianceRule rule) {
        try {
            if (rule.getMatchType() == MatchType.KEYWORD) {
                return Pattern.compile(Pattern.quote(rule.getPattern()));
            }
            return Pattern.compile(rule.getPattern());
        } catch (PatternSyntaxException ex) {
            log.warn("規則 {} 的 pattern 無法編譯，已略過：{}", rule.getRuleCode(), ex.getMessage());
            return null;
        }
    }

    /**
     * 合併：範圍重疊時只保留一筆。優先順序：
     * 風險較高 → 規則層優先於 LLM（同一範圍兩者都命中時保留規則層）→ 範圍較長 → 位置較前。
     * 做法：依優先順序排好，一筆一筆放進結果，和已放入的有重疊就丟掉。
     */
    List<Detection> merge(List<Detection> candidates) {
        List<Detection> sorted = new ArrayList<>(candidates);
        sorted.sort(Comparator
                .comparingInt((Detection d) -> d.riskLevel().getPriority()).reversed()
                .thenComparing(d -> d.detector() == Detector.RULE ? 0 : 1)
                .thenComparing(Comparator.comparingInt(Detection::length).reversed())
                .thenComparingInt(Detection::start));

        List<Detection> accepted = new ArrayList<>();
        for (Detection candidate : sorted) {
            boolean overlapsAccepted = accepted.stream().anyMatch(candidate::overlaps);
            if (!overlapsAccepted) {
                accepted.add(candidate);
            }
        }
        accepted.sort(Comparator.comparingInt(Detection::start));
        return accepted;
    }

    /** 白名單排除：被 ALLOW 命中「完整覆蓋」的結果移除 */
    List<Detection> removeWhitelisted(List<Detection> detections, List<Detection> allowHits) {
        return detections.stream()
                .filter(d -> allowHits.stream().noneMatch(allow -> allow.covers(d)))
                .toList();
    }
}
