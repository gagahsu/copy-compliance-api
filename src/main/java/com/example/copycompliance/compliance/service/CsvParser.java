package com.example.copycompliance.compliance.service;

import java.util.ArrayList;
import java.util.List;

/**
 * 簡單的 CSV 解析：逗號分隔，欄位可以用雙引號包住（裡面可以有逗號），雙引號寫兩次代表一個雙引號。
 * 一行就是一筆，不支援欄位內換行。
 */
public final class CsvParser {

    private CsvParser() {
    }

    public static List<String> parseLine(String line) {
        List<String> fields = new ArrayList<>();
        StringBuilder current = new StringBuilder();
        boolean inQuotes = false;
        for (int i = 0; i < line.length(); i++) {
            char c = line.charAt(i);
            if (inQuotes) {
                if (c == '"' && i + 1 < line.length() && line.charAt(i + 1) == '"') {
                    current.append('"');
                    i++;
                } else if (c == '"') {
                    inQuotes = false;
                } else {
                    current.append(c);
                }
            } else if (c == '"') {
                inQuotes = true;
            } else if (c == ',') {
                fields.add(current.toString().trim());
                current.setLength(0);
            } else {
                current.append(c);
            }
        }
        fields.add(current.toString().trim());
        return fields;
    }
}
