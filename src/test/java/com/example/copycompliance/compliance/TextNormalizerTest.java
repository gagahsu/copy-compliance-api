package com.example.copycompliance.compliance;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import com.example.copycompliance.compliance.engine.NormalizedText;
import com.example.copycompliance.compliance.engine.TextNormalizer;

class TextNormalizerTest {

    private final TextNormalizer normalizer = new TextNormalizer();

    @Test
    @DisplayName("全形英數與符號轉成半形，長度不變")
    void fullwidthToHalfwidth() {
        NormalizedText result = normalizer.normalize("ＡＢＣ１２３％");

        assertThat(result.text()).isEqualTo("ABC123%");
        assertThat(result.toOriginal()).containsExactly(0, 1, 2, 3, 4, 5, 6);
    }

    @Test
    @DisplayName("連續空白（含全形空白、Tab）合併成一個，對照表指回原文")
    void collapseWhitespace() {
        NormalizedText result = normalizer.normalize("好喝　 \t降血壓");

        assertThat(result.text()).isEqualTo("好喝 降血壓");
        // 「降」在正規化後是第 3 個字元，在原文是第 5 個
        assertThat(result.originalStart(3)).isEqualTo(5);
        assertThat(result.originalEnd(6)).isEqualTo(8);
    }

    @Test
    @DisplayName("換行不合併，用來分隔標題、賣點與描述")
    void keepNewlines() {
        assertThat(normalizer.normalize("標題\n\n描述").text()).isEqualTo("標題\n\n描述");
    }

    @Test
    @DisplayName("emoji 佔兩個 UTF-16 位置，對照表不會錯位")
    void emoji() {
        NormalizedText result = normalizer.normalize("😀降血壓");

        assertThat(result.text()).isEqualTo("😀降血壓");
        assertThat(result.originalStart(2)).isEqualTo(2);
    }
}
