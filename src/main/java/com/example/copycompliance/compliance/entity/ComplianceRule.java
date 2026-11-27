package com.example.copycompliance.compliance.entity;

import com.example.copycompliance.category.entity.Category;
import com.example.copycompliance.common.entity.BaseEntity;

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

/** 法規規則（對應資料表 compliance_rules） */
@Entity
@Table(name = "compliance_rules")
public class ComplianceRule extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "category_id")
    private Category category;

    @Column(name = "rule_code", nullable = false, unique = true, length = 30)
    private String ruleCode;

    @Enumerated(EnumType.STRING)
    @Column(name = "match_type", nullable = false, length = 20)
    private MatchType matchType;

    @Column(nullable = false, length = 200)
    private String pattern;

    @Enumerated(EnumType.STRING)
    @Column(name = "risk_level", nullable = false, length = 10)
    private RiskLevel riskLevel;

    @Column(name = "legal_basis", nullable = false, length = 100)
    private String legalBasis;

    @Column(nullable = false, length = 300)
    private String reason;

    @Column(length = 300)
    private String suggestion;

    @Column(nullable = false)
    private boolean enabled;

    protected ComplianceRule() {
    }

    public ComplianceRule(Category category, String ruleCode) {
        this.category = category;
        this.ruleCode = ruleCode;
    }

    /** 修改規則內容（後台維護、CSV 匯入共用） */
    public void update(Category category, MatchType matchType, String pattern, RiskLevel riskLevel,
            String legalBasis, String reason, String suggestion, boolean enabled) {
        this.category = category;
        this.matchType = matchType;
        this.pattern = pattern;
        this.riskLevel = riskLevel;
        this.legalBasis = legalBasis;
        this.reason = reason;
        this.suggestion = suggestion;
        this.enabled = enabled;
    }

    public Long getId() {
        return id;
    }

    public Category getCategory() {
        return category;
    }

    public String getRuleCode() {
        return ruleCode;
    }

    public MatchType getMatchType() {
        return matchType;
    }

    public String getPattern() {
        return pattern;
    }

    public RiskLevel getRiskLevel() {
        return riskLevel;
    }

    public String getLegalBasis() {
        return legalBasis;
    }

    public String getReason() {
        return reason;
    }

    public String getSuggestion() {
        return suggestion;
    }

    public boolean isEnabled() {
        return enabled;
    }
}
