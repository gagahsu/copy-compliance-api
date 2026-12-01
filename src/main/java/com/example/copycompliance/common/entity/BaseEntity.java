package com.example.copycompliance.common.entity;

import java.time.LocalDateTime;

import org.hibernate.annotations.CreationTimestamp;
import org.hibernate.annotations.UpdateTimestamp;

import jakarta.persistence.Column;
import jakarta.persistence.MappedSuperclass;

/**
 * 所有資料表共用的欄位：created_at、updated_at。
 * 其他 Entity 繼承這個類別，就不用每個都重寫一次。
 */
@MappedSuperclass
public abstract class BaseEntity {

    /** 新增時由 Hibernate 自動填入目前時間，之後不再改變 */
    @CreationTimestamp
    @Column(name = "created_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;

    /** 每次更新時由 Hibernate 自動改成目前時間 */
    @UpdateTimestamp
    @Column(name = "updated_at", nullable = false)
    private LocalDateTime updatedAt;

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }

    public LocalDateTime getUpdatedAt() {
        return updatedAt;
    }
}
