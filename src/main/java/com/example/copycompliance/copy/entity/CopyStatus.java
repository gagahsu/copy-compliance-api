package com.example.copycompliance.copy.entity;

import com.example.copycompliance.common.exception.InvalidStateException;

/**
 * 文案狀態機（SPEC 第 6 節）。所有狀態轉換都集中在這裡：
 * 每個方法檢查「目前狀態能不能做這個動作」，可以就回傳下一個狀態，不行就丟 409 INVALID_STATE。
 *
 * <pre>
 * DRAFT ──檢核──► CHECKED ──送審──► SUBMITTED ──核准──► APPROVED
 *   ▲               │                  │
 *   └──新增版本─────┘                  └──退回──► REJECTED ──新增版本──► DRAFT
 * </pre>
 */
public enum CopyStatus {
    DRAFT, CHECKED, SUBMITTED, APPROVED, REJECTED;

    /** 檢核：DRAFT → CHECKED */
    public CopyStatus check() {
        requireIn("檢核", DRAFT);
        return CHECKED;
    }

    /** 新增版本：DRAFT、CHECKED、REJECTED → DRAFT */
    public CopyStatus newVersion() {
        requireIn("新增版本", DRAFT, CHECKED, REJECTED);
        return DRAFT;
    }

    /** 送審：CHECKED → SUBMITTED（「沒有 HIGH」的條件由 Service 檢查） */
    public CopyStatus submit() {
        requireIn("送審", CHECKED);
        return SUBMITTED;
    }

    /** 核准：SUBMITTED → APPROVED */
    public CopyStatus approve() {
        requireIn("核准", SUBMITTED);
        return APPROVED;
    }

    /** 退回：SUBMITTED → REJECTED */
    public CopyStatus reject() {
        requireIn("退回", SUBMITTED);
        return REJECTED;
    }

    private void requireIn(String action, CopyStatus... allowed) {
        for (CopyStatus status : allowed) {
            if (this == status) {
                return;
            }
        }
        throw new InvalidStateException("文案狀態為 " + this + "，無法" + action);
    }
}
