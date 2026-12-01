package com.example.copycompliance.copy.entity;

import com.example.copycompliance.common.entity.BaseEntity;
import com.example.copycompliance.product.entity.Product;
import com.example.copycompliance.user.entity.User;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;

/**
 * 文案（對應資料表 copies）。內容放在 CopyVersion，這裡只記錄狀態與目前版本號。
 * 狀態沒有 setter，只能透過下面的動作方法改變，每個方法都經過 CopyStatus 的狀態機檢查。
 */
@Entity
@Table(name = "copies")
public class Copy extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "product_id")
    private Product product;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private CopySource source;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private CopyStatus status;

    @Column(name = "current_version", nullable = false)
    private int currentVersion;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "created_by")
    private User createdBy;

    protected Copy() {
    }

    /** 新文案：狀態 DRAFT、版本 1 */
    public Copy(Product product, CopySource source, User createdBy) {
        this.product = product;
        this.source = source;
        this.createdBy = createdBy;
        this.status = CopyStatus.DRAFT;
        this.currentVersion = 1;
    }

    /** 新增版本：狀態回到 DRAFT，回傳新的版本號 */
    public int startNewVersion() {
        this.status = status.newVersion();
        this.currentVersion++;
        return currentVersion;
    }

    public void markChecked() {
        this.status = status.check();
    }

    public void submit() {
        this.status = status.submit();
    }

    public void approve() {
        this.status = status.approve();
    }

    public void reject() {
        this.status = status.reject();
    }

    public boolean isOwnedBy(Long userId) {
        return createdBy.getId().equals(userId);
    }

    public Long getId() {
        return id;
    }

    public Product getProduct() {
        return product;
    }

    public CopySource getSource() {
        return source;
    }

    public CopyStatus getStatus() {
        return status;
    }

    public int getCurrentVersion() {
        return currentVersion;
    }

    public User getCreatedBy() {
        return createdBy;
    }
}
