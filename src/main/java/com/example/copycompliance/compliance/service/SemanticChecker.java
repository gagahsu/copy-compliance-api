package com.example.copycompliance.compliance.service;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;

import org.springframework.stereotype.Component;

import com.example.copycompliance.compliance.engine.Detection;
import com.example.copycompliance.compliance.entity.Detector;
import com.example.copycompliance.compliance.entity.RiskLevel;
import com.example.copycompliance.llm.LlmJsonCaller;
import com.example.copycompliance.llm.LlmOptions;

/**
 * 語意判斷層：請 LLM 找出「沒有命中規則、但暗示違規」的句子（SPEC 5.1 第 4 步、5.3）。
 * LLM 只回傳 quote（原文片段），位置由後端用 quote 在原文中搜尋；找不到的結果直接丟棄。
 */
@Component
public class SemanticChecker {

    private static final Set<String> ALLOWED_LEVELS = Set.of("HIGH", "MEDIUM", "HINT");

    private final LlmJsonCaller llmJsonCaller;

    public SemanticChecker(LlmJsonCaller llmJsonCaller) {
        this.llmJsonCaller = llmJsonCaller;
    }

    /** LLM 回覆格式 */
    public record SemanticResult(List<SemanticFinding> findings) {
    }

    public record SemanticFinding(String quote, String riskLevel, String legalBasis, String reason, String suggestion) {
    }

    public List<Detection> check(String fullText, String categoryName, String legalSummary, List<Detection> ruleHits) {
        String hitList = ruleHits.isEmpty() ? "（無）" : ruleHits.stream()
                .map(h -> "- 「" + h.matchedText() + "」" + h.riskLevel() + "：" + h.reason())
                .collect(Collectors.joining("\n"));
        String systemPrompt = """
                你是「%s」品類的廣告法規檢核助理。依照下列法規摘要，找出文案中「沒有直接寫明、但暗示違反法規」的句子，
                例如暗示療效或誇大的說法。規則比對已經找到的詞句不用重複列出。

                【法規摘要】
                %s

                【輸出格式】
                只輸出一個 JSON 物件，不要有其他文字：
                {"findings": [{"quote": "原文片段", "riskLevel": "HIGH|MEDIUM|HINT", "legalBasis": "條文依據", "reason": "理由", "suggestion": "具體改寫文字"}]}
                quote 必須是文案中一字不差的片段。沒有問題就回傳 {"findings": []}。
                """.formatted(categoryName, legalSummary == null ? "" : legalSummary);
        String userPrompt = "【規則比對已命中】\n" + hitList + "\n\n【檢核全文】\n" + fullText;

        SemanticResult result = llmJsonCaller.call(systemPrompt, userPrompt, LlmOptions.forCheck(),
                SemanticResult.class, r -> r.findings() != null);
        return toDetections(fullText, result.findings());
    }

    /** 驗證每一筆並換成位置。欄位不完整、等級不合法、在原文找不到的都丟棄 */
    List<Detection> toDetections(String fullText, List<SemanticFinding> findings) {
        List<Detection> detections = new ArrayList<>();
        for (SemanticFinding f : findings) {
            if (f == null || isBlank(f.quote()) || f.quote().length() > 300
                    || f.riskLevel() == null || !ALLOWED_LEVELS.contains(f.riskLevel())
                    || isBlank(f.legalBasis()) || isBlank(f.reason())) {
                continue;
            }
            int start = fullText.indexOf(f.quote());
            if (start < 0) {
                continue;
            }
            detections.add(new Detection(null, Detector.LLM, f.quote(), start, start + f.quote().length(),
                    RiskLevel.valueOf(f.riskLevel()), cut(f.legalBasis(), 100), cut(f.reason(), 300),
                    f.suggestion() == null ? null : cut(f.suggestion(), 500)));
        }
        return detections;
    }

    private static boolean isBlank(String s) {
        return s == null || s.isBlank();
    }

    private static String cut(String s, int max) {
        return s.length() <= max ? s : s.substring(0, max);
    }
}
