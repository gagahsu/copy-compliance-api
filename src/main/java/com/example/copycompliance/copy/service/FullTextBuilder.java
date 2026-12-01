package com.example.copycompliance.copy.service;

import java.util.List;

/**
 * 組「檢核全文」：title + \n + 各 bullet 以 \n 串接 + \n + description（SPEC 第 4 節）。
 * 檢核結果的位置都指向這份全文，前端標色直接用後端回傳的 fullText，兩邊不會不一致。
 */
public final class FullTextBuilder {

    private FullTextBuilder() {
    }

    public static String build(String title, List<String> bullets, String description) {
        return title + "\n" + String.join("\n", bullets) + "\n" + description;
    }
}
