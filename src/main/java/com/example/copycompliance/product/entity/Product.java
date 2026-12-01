package com.example.copycompliance.product.entity;

import java.util.ArrayList;
import java.util.List;

import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.type.SqlTypes;

import com.example.copycompliance.category.entity.Category;
import com.example.copycompliance.common.entity.BaseEntity;
import com.example.copycompliance.user.entity.User;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;

/** 商品（對應資料表 products） */
@Entity
@Table(name = "products")
public class Product extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    /** 多個商品屬於同一個品類。LAZY：用到時才查詢品類 */
    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "category_id")
    private Category category;

    @Column(nullable = false, length = 100)
    private String name;

    @Column(length = 200)
    private String spec;

    @Column(columnDefinition = "TEXT")
    private String ingredients;

    @Column(length = 50)
    private String origin;

    /** MySQL 的 JSON 欄位，Java 端是 List&lt;String&gt; */
    @JdbcTypeCode(SqlTypes.JSON)
    @Column(name = "selling_points", nullable = false)
    private List<String> sellingPoints = new ArrayList<>();

    @Column(nullable = false, length = 30)
    private String channel;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "created_by")
    private User createdBy;

    protected Product() {
    }

    public Product(Category category, User createdBy) {
        this.category = category;
        this.createdBy = createdBy;
    }

    /** 修改商品內容。把所有可修改欄位集中在一個方法，比一堆 setter 清楚 */
    public void update(Category category, String name, String spec, String ingredients, String origin,
            List<String> sellingPoints, String channel) {
        this.category = category;
        this.name = name;
        this.spec = spec;
        this.ingredients = ingredients;
        this.origin = origin;
        this.sellingPoints = new ArrayList<>(sellingPoints);
        this.channel = channel;
    }

    public Long getId() {
        return id;
    }

    public Category getCategory() {
        return category;
    }

    public String getName() {
        return name;
    }

    public String getSpec() {
        return spec;
    }

    public String getIngredients() {
        return ingredients;
    }

    public String getOrigin() {
        return origin;
    }

    public List<String> getSellingPoints() {
        return sellingPoints;
    }

    public String getChannel() {
        return channel;
    }

    public User getCreatedBy() {
        return createdBy;
    }
}
