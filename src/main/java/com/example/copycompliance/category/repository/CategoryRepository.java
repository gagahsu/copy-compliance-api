package com.example.copycompliance.category.repository;

import java.util.List;
import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;

import com.example.copycompliance.category.entity.Category;

/**
 * 品類的資料存取。
 * 只要宣告介面，Spring Data JPA 會依「方法名稱」自動產生 SQL。
 */
public interface CategoryRepository extends JpaRepository<Category, Long> {

    /** 查詢啟用中的品類，依 id 由小到大排序（SELECT ... WHERE enabled = true ORDER BY id） */
    List<Category> findByEnabledTrueOrderByIdAsc();

    /** 後台用：包含停用的品類 */
    List<Category> findAllByOrderByIdAsc();

    Optional<Category> findByCode(String code);
}
