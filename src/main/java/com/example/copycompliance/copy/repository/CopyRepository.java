package com.example.copycompliance.copy.repository;

import java.util.Optional;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import com.example.copycompliance.copy.entity.Copy;
import com.example.copycompliance.copy.entity.CopyStatus;

public interface CopyRepository extends JpaRepository<Copy, Long> {

    /**
     * 文案列表。status 或 createdById 傳 null 代表「不篩選」。
     * 採購人員只看自己的文案，所以會傳自己的 id；主管與管理員傳 null。
     */
    @EntityGraph(attributePaths = { "product", "createdBy" })
    @Query("""
            select c from Copy c
            where (:status is null or c.status = :status)
              and (:createdById is null or c.createdBy.id = :createdById)
            """)
    Page<Copy> search(@Param("status") CopyStatus status, @Param("createdById") Long createdById, Pageable pageable);

    /** 詳情用：商品、品類、建立者一起查出來 */
    @EntityGraph(attributePaths = { "product", "product.category", "createdBy" })
    Optional<Copy> findWithDetailsById(Long id);
}
