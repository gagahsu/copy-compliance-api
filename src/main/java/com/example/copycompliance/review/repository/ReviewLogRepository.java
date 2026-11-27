package com.example.copycompliance.review.repository;

import java.util.List;

import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;

import com.example.copycompliance.review.entity.ReviewLog;

public interface ReviewLogRepository extends JpaRepository<ReviewLog, Long> {

    /** 最新的在前面：前端取第一筆當作退回理由 */
    @EntityGraph(attributePaths = "reviewer")
    List<ReviewLog> findByCopyIdOrderByIdDesc(Long copyId);
}
