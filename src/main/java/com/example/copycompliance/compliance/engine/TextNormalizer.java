package com.example.copycompliance.compliance.engine;

/**
 * 文字正規化：全形英數符號轉半形、連續空白合併成一個。
 * 同時記錄每個字元在原文的位置，檢核結果才能換算回使用者看到的原文。
 *
 * 位置一律是 Java String 的 index（UTF-16），和前端 JavaScript 相同。
 * emoji 在 UTF-16 佔 2 個位置，這裡一個一個 char 複製，所以對照表不會錯位。
 */
public class TextNormalizer {

    /** 全形「！」到「～」的範圍，減掉這個差值就是對應的半形字元 */
    private static final char FULLWIDTH_START = '！';
    private static final char FULLWIDTH_END = '～';
    private static final int FULLWIDTH_OFFSET = 0xFEE0;
    private static final char FULLWIDTH_SPACE = '　';

    public NormalizedText normalize(String original) {
        StringBuilder text = new StringBuilder(original.length());
        int[] toOriginal = new int[original.length()];
        int length = 0;
        boolean lastWasSpace = false;

        for (int i = 0; i < original.length(); i++) {
            char c = original.charAt(i);

            if (c == ' ' || c == '\t' || c == FULLWIDTH_SPACE) {
                // 連續空白只保留第一個；換行 \n 不算空白，保留下來區分標題、賣點、描述
                if (lastWasSpace) {
                    continue;
                }
                c = ' ';
                lastWasSpace = true;
            } else {
                lastWasSpace = false;
                if (c >= FULLWIDTH_START && c <= FULLWIDTH_END) {
                    c = (char) (c - FULLWIDTH_OFFSET);
                }
            }

            text.append(c);
            toOriginal[length] = i;
            length++;
        }

        int[] map = new int[length];
        System.arraycopy(toOriginal, 0, map, 0, length);
        return new NormalizedText(text.toString(), map);
    }
}
