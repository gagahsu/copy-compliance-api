package com.example.copycompliance.compliance.entity;

import com.example.copycompliance.common.entity.BaseEntity;
import com.example.copycompliance.compliance.engine.Detection;
import com.example.copycompliance.copy.entity.CopyVersion;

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

/** 一筆檢核結果（對應資料表 compliance_findings） */
@Entity
@Table(name = "compliance_findings")
public class ComplianceFinding extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "copy_version_id")
    private CopyVersion copyVersion;

    @Column(name = "rule_id")
    private Long ruleId;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 10)
    private Detector detector;

    @Column(name = "matched_text", nullable = false, length = 300)
    private String matchedText;

    @Column(name = "start_pos", nullable = false)
    private int startPos;

    @Column(name = "end_pos", nullable = false)
    private int endPos;

    @Enumerated(EnumType.STRING)
    @Column(name = "risk_level", nullable = false, length = 10)
    private RiskLevel riskLevel;

    @Column(name = "legal_basis", nullable = false, length = 100)
    private String legalBasis;

    @Column(nullable = false, length = 300)
    private String reason;

    @Column(length = 500)
    private String suggestion;

    protected ComplianceFinding() {
    }

    public ComplianceFinding(CopyVersion copyVersion, Detection d) {
        this.copyVersion = copyVersion;
        this.ruleId = d.ruleId();
        this.detector = d.detector();
        this.matchedText = d.matchedText();
        this.startPos = d.start();
        this.endPos = d.end();
        this.riskLevel = d.riskLevel();
        this.legalBasis = d.legalBasis();
        this.reason = d.reason();
        this.suggestion = d.suggestion();
    }

    public Long getId() {
        return id;
    }

    public Long getRuleId() {
        return ruleId;
    }

    public Detector getDetector() {
        return detector;
    }

    public String getMatchedText() {
        return matchedText;
    }

    public int getStartPos() {
        return startPos;
    }

    public int getEndPos() {
        return endPos;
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
}
