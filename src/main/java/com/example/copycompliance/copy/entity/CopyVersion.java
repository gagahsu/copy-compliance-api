package com.example.copycompliance.copy.entity;

import java.util.ArrayList;
import java.util.List;

import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.type.SqlTypes;

import com.example.copycompliance.common.entity.BaseEntity;
import com.example.copycompliance.copy.service.FullTextBuilder;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;

/**
 * 文案版本（對應資料表 copy_versions）。
 * 建立後文案內容不再改變，每次修改文案都新增一個版本。
 * 例外是 imagePrompt 與 imageText：它們是依這個版本另外產生的附加資料，不是文案內容，可以重新產生。
 */
@Entity
@Table(name = "copy_versions")
public class CopyVersion extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "copy_id")
    private Copy copy;

    @Column(name = "version_no", nullable = false)
    private int versionNo;

    @Column(nullable = false, length = 100)
    private String title;

    @JdbcTypeCode(SqlTypes.JSON)
    @Column(nullable = false)
    private List<String> bullets = new ArrayList<>();

    @Column(nullable = false, columnDefinition = "TEXT")
    private String description;

    /** 生成時使用的模板；匯入的文案為 null */
    @Column(name = "template_id")
    private Long templateId;

    @Column(name = "llm_model", length = 100)
    private String llmModel;

    /** 依這個版本產生的商品圖 prompt；還沒產生時為 null */
    @Column(name = "image_prompt", columnDefinition = "TEXT")
    private String imagePrompt;

    /** 這個版本附的商品圖（copy_images.id）；沒有圖片為 null */
    @Column(name = "image_id")
    private Long imageId;

    /** 檢核時從商品圖讀出的文字；圖上文字的檢核結果位置指向這份文字 */
    @Column(name = "image_text", columnDefinition = "TEXT")
    private String imageText;

    protected CopyVersion() {
    }

    public CopyVersion(Copy copy, int versionNo, String title, List<String> bullets, String description,
            Long templateId, String llmModel, Long imageId) {
        this.copy = copy;
        this.versionNo = versionNo;
        this.title = title;
        this.bullets = new ArrayList<>(bullets);
        this.description = description;
        this.templateId = templateId;
        this.llmModel = llmModel;
        this.imageId = imageId;
    }

    /** 檢核全文（SPEC 第 4 節的組合規則） */
    public String fullText() {
        return FullTextBuilder.build(title, bullets, description);
    }

    public Long getId() {
        return id;
    }

    public Copy getCopy() {
        return copy;
    }

    public int getVersionNo() {
        return versionNo;
    }

    public String getTitle() {
        return title;
    }

    public List<String> getBullets() {
        return bullets;
    }

    public String getDescription() {
        return description;
    }

    public Long getTemplateId() {
        return templateId;
    }

    public String getLlmModel() {
        return llmModel;
    }

    public String getImagePrompt() {
        return imagePrompt;
    }

    public Long getImageId() {
        return imageId;
    }

    public boolean hasImage() {
        return imageId != null;
    }

    public String getImageText() {
        return imageText;
    }

    /** 存入（或覆蓋）檢核時讀出的圖上文字 */
    public void attachImageText(String imageText) {
        this.imageText = imageText;
    }

    /** 存入（或覆蓋）圖片 prompt。不影響文案內容與檢核結果 */
    public void attachImagePrompt(String imagePrompt) {
        this.imagePrompt = imagePrompt;
    }
}
