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
        return new ExportFile("copy-" + copyId + ".txt", "text/plain; charset=UTF-8",
                sb.toString().getBytes(StandardCharsets.UTF_8));
    }

    public ExportFile toCsv(Long copyId, String productName, CopyVersion v) {
        List<String> header = List.of("商品", "版本", "標題", "賣點1", "賣點2", "賣點3", "描述");
        List<String> row = new ArrayList<>();
        row.add(productName);
        row.add(String.valueOf(v.getVersionNo()));
        row.add(v.getTitle());
        row.addAll(v.getBullets());
        row.add(v.getDescription());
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
