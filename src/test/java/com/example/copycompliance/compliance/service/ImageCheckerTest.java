package com.example.copycompliance.compliance.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.mock;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import com.example.copycompliance.compliance.engine.Detection;
import com.example.copycompliance.compliance.entity.Detector;
import com.example.copycompliance.compliance.entity.RiskLevel;
import com.example.copycompliance.compliance.service.ImageChecker.VisionElement;
import com.example.copycompliance.llm.LlmJsonCaller;

/** LLM 回傳的畫面元素要先驗證，不完整或等級不合法的丟掉 */
class ImageCheckerTest {

    private final ImageChecker checker = new ImageChecker(mock(LlmJsonCaller.class));

    @Test
    @DisplayName("合法的畫面元素轉成沒有位置的 Detection；不合法的丟棄")
    void toDetections() {
        List<Detection> detections = checker.toDetections(List.of(
                new VisionElement("穿白袍的醫師拿著商品", "HIGH", "食安法第 28 條第 2 項", "醫療意象", "換成一般人飲用的情境"),
                new VisionElement("體重計", "LOW", "準則第 4 條", "等級不合法", null),
                new VisionElement("", "HIGH", "x", "沒有描述", null),
                new VisionElement("量尺", "MEDIUM", "準則第 4 條", " ", null)));

        assertThat(detections).hasSize(1);
        Detection d = detections.get(0);
        assertThat(d.matchedText()).isEqualTo("穿白袍的醫師拿著商品");
        assertThat(d.detector()).isEqualTo(Detector.LLM);
        assertThat(d.riskLevel()).isEqualTo(RiskLevel.HIGH);
        assertThat(d.start()).isZero();
        assertThat(d.end()).isZero();
    }
}
