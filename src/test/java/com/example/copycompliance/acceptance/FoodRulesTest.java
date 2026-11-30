package com.example.copycompliance.acceptance;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

import com.example.copycompliance.category.repository.CategoryRepository;
import com.example.copycompliance.compliance.engine.ComplianceEngine;
import com.example.copycompliance.compliance.engine.Detection;
import com.example.copycompliance.compliance.entity.ComplianceRule;
import com.example.copycompliance.compliance.repository.ComplianceRuleRepository;

/**
 * 食品種子規則與認定準則原文的對照（V11 修正後）。
 * 條文：認定準則第 5 條第 1 款（疾病、症狀）、第 2 款（導致疾病有關之體內成分）；附件一為通常得使用之詞句。
 */
@SpringBootTest
class FoodRulesTest {

    @Autowired
    private CategoryRepository categoryRepository;

    @Autowired
    private ComplianceRuleRepository ruleRepository;

    private final ComplianceEngine engine = new ComplianceEngine();

    private List<Detection> check(String text) {
        Long foodId = categoryRepository.findByCode("FOOD").orElseThrow().getId();
        List<ComplianceRule> rules = ruleRepository.findByCategoryIdAndEnabledTrue(foodId);
        return engine.check(text, rules, List.of());
    }

    @Test
    @DisplayName("降血脂屬第 5 條第 2 款（體內成分），降血壓屬第 1 款（症狀）")
    void articleOfMedicalClaims() {
        assertThat(check("幫助降血脂").get(0).legalBasis()).isEqualTo("準則第 5 條第 2 款");
        assertThat(check("幫助降血壓").get(0).legalBasis()).isEqualTo("準則第 5 條第 1 款");
        assertThat(check("止咳良方").get(0).legalBasis()).isEqualTo("準則第 5 條第 1 款");
    }

    @Test
    @DisplayName("附件一的詞句（幫助入睡、退火、潤喉、清涼解渴）不會被標示")
    void annexOnePhrasesAreAllowed() {
        assertThat(check("睡前一杯幫助入睡")).isEmpty();
        assertThat(check("夏天喝了退火又潤喉，清涼解渴")).isEmpty();
    }

    @Test
    @DisplayName("附件一以外的類似說法仍會被標示（促進睡眠）")
    void nonAnnexPhraseIsStillFlagged() {
        assertThat(check("促進睡眠")).isNotEmpty();
    }

    @Test
    @DisplayName("Q&A 例句：中藥材效能（第 5 條第 3 款）、體內成分（第 2 款）、清血（第 1 款，HIGH）")
    void qaMedicalExamples() {
        assertThat(check("健脾養胃").get(0).legalBasis()).isEqualTo("準則第 5 條第 3 款");
        assertThat(check("補腎").get(0).legalBasis()).isEqualTo("準則第 5 條第 3 款");
        assertThat(check("解肝毒").get(0).legalBasis()).isEqualTo("準則第 5 條第 2 款");
        assertThat(check("天天清血").get(0).riskLevel().name()).isEqualTo("HIGH");
        assertThat(check("祛痰止喘").get(0).riskLevel().name()).isEqualTo("HIGH");
    }

    @Test
    @DisplayName("Q&A 例句：生理功能（第 4 條第 1 項第 3 款）與公文書字號（第 4 款）為 MEDIUM")
    void qaMisleadingExamples() {
        assertThat(check("補腦又增高").get(0).legalBasis()).isEqualTo("準則第 4 條第 1 項第 3 款");
        assertThat(check("領有衛署食字第0000號").get(0).legalBasis()).isEqualTo("準則第 4 條第 1 項第 4 款");
    }

    @Test
    @DisplayName("中藥材詞不誤判常見字組合：溫和胃、強心針不標示，單獨的和胃、強心仍標示")
    void herbalSubstringFalsePositives() {
        assertThat(check("口感溫和胃不刺激")).isEmpty();
        assertThat(check("像打了一劑強心針")).isEmpty();
        assertThat(check("和胃又強心")).hasSize(2);
    }
}
