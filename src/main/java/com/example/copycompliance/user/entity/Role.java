package com.example.copycompliance.user.entity;

/**
 * 使用者角色，照 SPEC 第 2 節。角色是系統權限的一部分（不是業務資料），所以用 enum。
 */
public enum Role {
    /** 採購人員 */
    BUYER,
    /** 審核主管 */
    REVIEWER,
    /** 管理員 */
    ADMIN
}
