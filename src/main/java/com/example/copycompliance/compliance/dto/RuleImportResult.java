package com.example.copycompliance.compliance.dto;

import java.util.List;

/** CSV 匯入結果：成功與失敗筆數，以及每一筆失敗的行號與原因 */
public record RuleImportResult(int successCount, int failureCount, List<Failure> failures) {

    public record Failure(int line, String reason) {
    }
}
