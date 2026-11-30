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
}
