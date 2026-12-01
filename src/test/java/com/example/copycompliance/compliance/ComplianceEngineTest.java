package com.example.copycompliance.compliance;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import com.example.copycompliance.compliance.engine.ComplianceEngine;
import com.example.copycompliance.compliance.engine.Detection;
import com.example.copycompliance.compliance.entity.ComplianceRule;
import com.example.copycompliance.compliance.entity.Detector;
import com.example.copycompliance.compliance.entity.MatchType;
import com.example.copycompliance.compliance.entity.RiskLevel;

/**
 * 檢核引擎單元測試。規則在測試裡建立，不連資料庫。
 * 涵蓋 CLAUDE.md 要求的情境：規則命中、白名單排除、位置換算（全形字與 emoji）、多條規則重疊。
 */
class ComplianceEngineTest {

    private final ComplianceEngine engine = new ComplianceEngine();

    private static ComplianceRule rule(String code, MatchType type, String pattern, RiskLevel level) {
        ComplianceRule rule = new ComplianceRule(null, code);
        rule.update(null, type, pattern, level, "測試條文", "測試理由", "測試建議", true);
        return rule;
    }

    private static final ComplianceRule HIGH_BLOOD_PRESSURE =
            rule("T-HIGH", MatchType.REGEX, "(降低|降)(血壓|血糖)", RiskLevel.HIGH);
    private static final ComplianceRule MEDIUM_HELP =
            rule("T-MED", MatchType.REGEX, "(幫助|促進)(消化|入睡)", RiskLevel.MEDIUM);
    private static final ComplianceRule HINT_PERCENT =
            rule("T-HINT", MatchType.REGEX, "100 ?%", RiskLevel.HINT);
    private static final ComplianceRule ALLOW_DIGEST =
            rule("T-ALLOW", MatchType.KEYWORD, "幫助消化", RiskLevel.ALLOW);

    private List<Detection> check(String text, ComplianceRule... rules) {
        return engine.check(text, List.of(rules), List.of());
    }

    @Test
    @DisplayName("規則命中：回傳原文片段與位置")
    void ruleHit() {
        List<Detection> result = check("每天一杯，幫你降血壓", HIGH_BLOOD_PRESSURE);

        assertThat(result).hasSize(1);
        Detection d = result.get(0);
        assertThat(d.matchedText()).isEqualTo("降血壓");
        assertThat(d.start()).isEqualTo(7);
        assertThat(d.end()).isEqualTo(10);
        assertThat(d.riskLevel()).isEqualTo(RiskLevel.HIGH);
        assertThat(d.detector()).isEqualTo(Detector.RULE);
    }

    @Test
    @DisplayName("同一條規則命中多次，每次都要回報")
    void multipleOccurrences() {
        assertThat(check("降血壓又降血糖", HIGH_BLOOD_PRESSURE)).extracting(Detection::matchedText)
                .containsExactly("降血壓", "降血糖");
    }

    @Test
    @DisplayName("白名單：被 ALLOW 完整覆蓋的命中會被移除")
    void whitelist() {
        assertThat(check("飯後一杯幫助消化", MEDIUM_HELP, ALLOW_DIGEST)).isEmpty();
        assertThat(check("睡前一杯幫助入睡", MEDIUM_HELP, ALLOW_DIGEST)).extracting(Detection::matchedText)
                .containsExactly("幫助入睡");
    }

    @Test
    @DisplayName("位置換算：全形字比對成功，位置與片段都指向原文")
    void fullwidthPosition() {
        List<Detection> result = check("品質１００％保證", HINT_PERCENT);

        assertThat(result).hasSize(1);
        assertThat(result.get(0).matchedText()).isEqualTo("１００％");
        assertThat(result.get(0).start()).isEqualTo(2);
        assertThat(result.get(0).end()).isEqualTo(6);
    }

    @Test
    @DisplayName("位置換算：emoji 與連續空白都不會造成錯位")
    void emojiAndSpaces() {
        String text = "😀好喝   降血壓";
        List<Detection> result = check(text, HIGH_BLOOD_PRESSURE);

        Detection d = result.get(0);
        assertThat(text.substring(d.start(), d.end())).isEqualTo("降血壓");
        assertThat(d.start()).isEqualTo(7);
    }

    @Test
    @DisplayName("多條規則重疊：保留風險較高的一筆")
    void overlapKeepsHigherRisk() {
        ComplianceRule mediumBlood = rule("T-MED2", MatchType.KEYWORD, "血壓", RiskLevel.MEDIUM);

        List<Detection> result = check("幫你降血壓", mediumBlood, HIGH_BLOOD_PRESSURE);

        assertThat(result).hasSize(1);
        assertThat(result.get(0).riskLevel()).isEqualTo(RiskLevel.HIGH);
        assertThat(result.get(0).matchedText()).isEqualTo("降血壓");
    }

    @Test
    @DisplayName("規則層與 LLM 命中同一範圍時保留規則層；不重疊的 LLM 結果保留")
    void mergeWithSemantic() {
        String text = "幫你降血壓，喝完整個人都輕盈了";
        Detection llmSame = new Detection(null, Detector.LLM, "降血壓", 2, 5, RiskLevel.HIGH, "AI", "AI", "AI");
        Detection llmOther = new Detection(null, Detector.LLM, "整個人都輕盈了", 8, 15, RiskLevel.MEDIUM, "AI", "AI", "AI");

        List<Detection> result = engine.check(text, List.of(HIGH_BLOOD_PRESSURE), List.of(llmSame, llmOther));

        assertThat(result).extracting(Detection::detector).containsExactly(Detector.RULE, Detector.LLM);
        assertThat(result.get(1).matchedText()).isEqualTo("整個人都輕盈了");
    }

    @Test
    @DisplayName("寫壞的 regex 會被略過，不會讓整個檢核失敗")
    void brokenRegexIsSkipped() {
        ComplianceRule broken = rule("T-BAD", MatchType.REGEX, "(降血壓", RiskLevel.HIGH);

        assertThat(check("降血壓", broken, HIGH_BLOOD_PRESSURE)).hasSize(1);
    }

    @Test
    @DisplayName("KEYWORD 照字面比對，不會被當成 regex")
    void keywordIsLiteral() {
        ComplianceRule keyword = rule("T-KW", MatchType.KEYWORD, "No.1", RiskLevel.HINT);

        assertThat(check("銷售No.1", keyword)).hasSize(1);
        assertThat(check("銷售No11", keyword)).isEmpty();
    }
}
