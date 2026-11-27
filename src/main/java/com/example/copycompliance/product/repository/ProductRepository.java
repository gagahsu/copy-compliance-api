package com.example.copycompliance.product.repository;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;

import com.example.copycompliance.product.entity.Product;

public interface ProductRepository extends JpaRepository<Product, Long> {

    /** 分頁查詢所有商品。@EntityGraph 讓品類與建立者一起查出來，避免每列各查一次（N+1 問題） */
    @EntityGraph(attributePaths = { "category", "createdBy" })
    Page<Product> findAllBy(Pageable pageable);
}
