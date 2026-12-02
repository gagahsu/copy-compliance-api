package com.example.copycompliance.category.entity;

import com.example.copycompliance.common.entity.BaseEntity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

/**
 * 品類（對應資料表 categories）。
 * 食品、化粧品…都是這張表裡的一筆資料，程式裡不寫死任何品類。
 */
@Entity
@Table(name = "categories")
public class Category extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true, length = 30)
    private String code;

    @Column(nullable = false, length = 50)
    private String name;

    /** 給 LLM 語意判斷用的法規摘要 */
    @Column(name = "legal_summary", columnDefinition = "TEXT")
    private String legalSummary;

    /** 品牌語氣規範（語氣、字數、禁用詞） */
    @Column(name = "brand_guide", columnDefinition = "TEXT")
    private String brandGuide;

    /** 圖片風格規範：產生商品圖 prompt 時使用，讓同品類的圖片風格一致 */
    @Column(name = "image_style_guide", columnDefinition = "TEXT")
    private String imageStyleGuide;

    /** 圖片檢核規範：禁止出現的畫面元素，檢核商品圖時給 LLM 參考；null 時只檢核圖上文字 */
    @Column(name = "image_check_guide", columnDefinition = "TEXT")
    private String imageCheckGuide;

    @Column(nullable = false)
    private boolean enabled;

    /** JPA 規定要有無參數建構子；設成 protected 避免其他程式誤用 */
    protected Category() {
    }

    public Category(String code, String name, String legalSummary, String brandGuide, String imageStyleGuide,
            String imageCheckGuide, boolean enabled) {
        this.code = code;
        this.name = name;
        this.legalSummary = legalSummary;
        this.brandGuide = brandGuide;
        this.imageStyleGuide = imageStyleGuide;
        this.imageCheckGuide = imageCheckGuide;
        this.enabled = enabled;
    }

    /** 後台修改品類 */
    public void update(String code, String name, String legalSummary, String brandGuide, String imageStyleGuide,
            String imageCheckGuide, boolean enabled) {
        this.code = code;
        this.name = name;
        this.legalSummary = legalSummary;
        this.brandGuide = brandGuide;
        this.imageStyleGuide = imageStyleGuide;
        this.imageCheckGuide = imageCheckGuide;
        this.enabled = enabled;
    }

    public Long getId() {
        return id;
    }

    public String getCode() {
        return code;
    }

    public String getName() {
        return name;
    }

    public String getLegalSummary() {
        return legalSummary;
    }

    public String getBrandGuide() {
        return brandGuide;
    }

    public String getImageStyleGuide() {
        return imageStyleGuide;
    }

    public String getImageCheckGuide() {
        return imageCheckGuide;
    }

    public boolean isEnabled() {
        return enabled;
    }
}
