package com.example.copycompliance.acceptance;

import static org.assertj.core.api.Assertions.assertThat;

import java.io.InputStream;
import java.util.ArrayList;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

import com.example.copycompliance.category.entity.Category;
import com.example.copycompliance.category.repository.CategoryRepository;
import com.example.copycompliance.compliance.engine.ComplianceEngine;
import com.example.copycompliance.compliance.engine.Detection;
import com.example.copycompliance.compliance.entity.ComplianceRule;
import com.example.copycompliance.compliance.entity.RiskLevel;
import com.example.copycompliance.compliance.repository.ComplianceRuleRepository;
import com.example.copycompliance.copy.service.FullTextBuilder;

import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.json.JsonMapper;

/**
 * 驗收測試（SPEC 第 10 節）：用 30 篇測試集計算高風險抓取率與誤報數。
 * 規則來自資料庫的種子資料，和正式環境相同；只測規則比對層，不呼叫 LLM。
 */
@SpringBootTest
class AcceptanceTest {

    /** 測試集的一篇文案 */
    record AcceptanceCase(String id, boolean expectHigh, String note, String title, List<String> bullets,
            String description) {
    }

    @Autowired
    private CategoryRepository categoryRepository;

    @Autowired
    private ComplianceRuleRepository ruleRepository;

    @Autowired
    private JsonMapper jsonMapper;

    private final ComplianceEngine engine = new ComplianceEngine();

    @Test
    @DisplayName("高風險抓取率 100%、合規文案被標為 HIGH 不超過 2 篇、每筆結果都有條文與理由")
    void acceptance() throws Exception {
        List<AcceptanceCase> cases;
        try (InputStream in = getClass().getResourceAsStream("/acceptance/cases.json")) {
            cases = jsonMapper.readValue(in, new TypeReference<List<AcceptanceCase>>() {
            });
        }
        Category food = categoryRepository.findByCode("FOOD").orElseThrow();
        List<ComplianceRule> rules = ruleRepository.findByCategoryIdAndEnabledTrue(food.getId());

        int violating = 0;
        int caught = 0;
        int compliant = 0;
        int falseHigh = 0;
        List<String> missed = new ArrayList<>();
        List<String> falseAlarms = new ArrayList<>();
        StringBuilder report = new StringBuilder("\n===== 驗收測試報告 =====\n");

        for (AcceptanceCase c : cases) {
            String fullText = FullTextBuilder.build(c.title(), c.bullets(), c.description());
            List<Detection> findings = engine.check(fullText, rules, List.of());
            boolean hasHigh = findings.stream().anyMatch(d -> d.riskLevel() == RiskLevel.HIGH);

            // 可追溯：每筆結果都要有條文依據與理由
            assertThat(findings).allSatisfy(d -> {
                assertThat(d.legalBasis()).isNotBlank();
                assertThat(d.reason()).isNotBlank();
                assertThat(fullText.substring(d.start(), d.end())).isEqualTo(d.matchedText());
            });

            if (c.expectHigh()) {
                violating++;
                if (hasHigh) {
                    caught++;
                } else {
                    missed.add(c.id() + " " + c.note());
                }
            } else {
                compliant++;
                if (hasHigh) {
                    falseHigh++;
                    falseAlarms.add(c.id() + " " + c.note());
                }
            }
            report.append(String.format("%s %-4s %s%n", c.id(), hasHigh ? "HIGH" : "-",
                    findings.stream().map(d -> d.riskLevel() + ":" + d.matchedText()).toList()));
        }

        report.append(String.format("高風險抓取率：%d / %d%n", caught, violating));
        report.append(String.format("合規文案被標為 HIGH：%d / %d 篇（上限 2 篇）%n", falseHigh, compliant));
        System.out.println(report);

        assertThat(missed).as("沒抓到的違規文案").isEmpty();
        assertThat(falseHigh).as("誤報篇數，誤報清單：" + falseAlarms).isLessThanOrEqualTo(2);
    }
}
