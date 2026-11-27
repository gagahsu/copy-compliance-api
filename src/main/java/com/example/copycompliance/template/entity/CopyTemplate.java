package com.example.copycompliance.template.entity;

import java.util.ArrayList;
import java.util.List;

import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.type.SqlTypes;

import com.example.copycompliance.category.entity.Category;
import com.example.copycompliance.common.entity.BaseEntity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;

/** 文案模板（對應資料表 copy_templates） */
@Entity
@Table(name = "copy_templates")
public class CopyTemplate extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "category_id")
    private Category category;

    @Column(nullable = false, length = 30)
    private String channel;

    @Column(name = "template_body", nullable = false, columnDefinition = "TEXT")
    private String templateBody;

    @JdbcTypeCode(SqlTypes.JSON)
    @Column(name = "few_shot_examples", nullable = false)
    private List<String> fewShotExamples = new ArrayList<>();

    @Column(nullable = false)
    private int version;

    @Column(nullable = false)
    private boolean enabled;

    protected CopyTemplate() {
    }

    public CopyTemplate(Category category) {
        this.category = category;
        this.version = 0;
    }

    /** 修改模板。每次修改版本號 +1，方便追查文案是用哪一版模板生成的 */
    public void update(Category category, String channel, String templateBody, List<String> fewShotExamples,
            boolean enabled) {
        this.category = category;
        this.channel = channel;
        this.templateBody = templateBody;
        this.fewShotExamples = new ArrayList<>(fewShotExamples);
        this.enabled = enabled;
        this.version++;
    }

    public Long getId() {
        return id;
    }

    public Category getCategory() {
        return category;
    }

    public String getChannel() {
        return channel;
    }

    public String getTemplateBody() {
        return templateBody;
    }

    public List<String> getFewShotExamples() {
        return fewShotExamples;
    }

    public int getVersion() {
        return version;
    }

    public boolean isEnabled() {
        return enabled;
    }
}
