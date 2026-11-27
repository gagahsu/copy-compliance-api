package com.example.copycompliance.compliance.entity;

/**
 * 風險等級（SPEC 第 5.2 節）。priority 越大越嚴重，合併重疊結果時保留較嚴重的一筆。
 * ALLOW 是白名單，不會出現在檢核結果裡。
 */
public enum RiskLevel {
    HIGH(3), MEDIUM(2), HINT(1), ALLOW(0);

    private final int priority;

    RiskLevel(int priority) {
        this.priority = priority;
    }

    public int getPriority() {
        return priority;
    }
}
