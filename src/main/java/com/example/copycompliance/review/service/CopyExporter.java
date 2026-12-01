package com.example.copycompliance.review.service;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

import org.springframework.stereotype.Component;

import com.example.copycompliance.copy.entity.CopyVersion;
import com.example.copycompliance.review.dto.ExportFile;

/** 把定稿轉成 txt 或 csv */
@Component
public class CopyExporter {

    /** UTF-8 BOM：讓 Excel 正確判斷 csv 的中文編碼 */
    private static final String BOM = "﻿";

    public ExportFile toTxt(Long copyId, String productName, CopyVersion v) {
        StringBuilder sb = new StringBuilder();
        sb.append(v.getTitle()).append("\n\n");
        for (String bullet : v.getBullets()) {
            sb.append("・").append(bullet).append("\n");
        }
        sb.append("\n").append(v.getDescription()).append("\n");
        if (v.getImagePrompt() != null) {
            sb.append("\n【圖片 prompt】\n").append(v.getImagePrompt()).append("\n");
        }
        return new ExportFile("copy-" + copyId + ".txt", "text/plain; charset=UTF-8",
                sb.toString().getBytes(StandardCharsets.UTF_8));
    }

    public ExportFile toCsv(Long copyId, String productName, CopyVersion v) {
        // 賣點數量依版本內容（匯入的文案不一定是 3 點），欄位名稱跟著產生
        List<String> header = new ArrayList<>(List.of("商品", "版本", "標題"));
        for (int i = 1; i <= v.getBullets().size(); i++) {
            header.add("賣點" + i);
        }
        header.add("描述");
        header.add("圖片 prompt");
        List<String> row = new ArrayList<>();
        row.add(productName);
        row.add(String.valueOf(v.getVersionNo()));
        row.add(v.getTitle());
        row.addAll(v.getBullets());
        row.add(v.getDescription());
        row.add(v.getImagePrompt());
        String csv = BOM + toCsvLine(header) + "\r\n" + toCsvLine(row) + "\r\n";
        return new ExportFile("copy-" + copyId + ".csv", "text/csv; charset=UTF-8",
                csv.getBytes(StandardCharsets.UTF_8));
    }

    /** CSV 欄位一律加雙引號，內容裡的雙引號寫兩次 */
    private String toCsvLine(List<String> values) {
        return String.join(",", values.stream()
                .map(value -> "\"" + (value == null ? "" : value.replace("\"", "\"\"")) + "\"")
                .toList());
    }
}
