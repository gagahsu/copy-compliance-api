package com.example.copycompliance.compliance.engine;

/**
 * 正規化後的文字，以及「正規化後位置 → 原文位置」的對照表。
 *
 * @param text       正規化後的文字（規則比對用）
 * @param toOriginal toOriginal[i] = 正規化後第 i 個字元在原文中的位置
 */
public record NormalizedText(String text, int[] toOriginal) {

    /** 正規化後的起點 → 原文起點 */
    public int originalStart(int normalizedStart) {
        return toOriginal[normalizedStart];
    }

    /** 正規化後的終點（不含）→ 原文終點（不含）：取最後一個字元的原文位置再加 1 */
    public int originalEnd(int normalizedEnd) {
        return toOriginal[normalizedEnd - 1] + 1;
    }
}
