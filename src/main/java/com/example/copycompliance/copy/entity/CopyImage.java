package com.example.copycompliance.copy.entity;

import com.example.copycompliance.common.entity.BaseEntity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.Lob;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;

/**
 * 商品圖（對應資料表 copy_images）。
 * 和文案版本分開存：版本只記 imageId，改文字產生新版本時沿用同一張圖，不用複製圖片。
 * 圖片建立後不再修改；換圖就是上傳一張新的，並建立新版本。
 */
@Entity
@Table(name = "copy_images")
public class CopyImage extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "copy_id")
    private Copy copy;

    /** image/jpeg、image/png 或 image/webp，由檔案內容判斷 */
    @Column(name = "content_type", nullable = false, length = 30)
    private String contentType;

    @Column(name = "size_bytes", nullable = false)
    private int sizeBytes;

    /** 圖片本體。@Lob 表示大型二進位資料，MySQL 用 LONGBLOB 存 */
    @Lob
    @Column(nullable = false, columnDefinition = "LONGBLOB")
    private byte[] content;

    protected CopyImage() {
    }

    public CopyImage(Copy copy, String contentType, byte[] content) {
        this.copy = copy;
        this.contentType = contentType;
        this.sizeBytes = content.length;
        this.content = content;
    }

    public Long getId() {
        return id;
    }

    public Copy getCopy() {
        return copy;
    }

    public String getContentType() {
        return contentType;
    }

    public int getSizeBytes() {
        return sizeBytes;
    }

    public byte[] getContent() {
        return content;
    }
}
