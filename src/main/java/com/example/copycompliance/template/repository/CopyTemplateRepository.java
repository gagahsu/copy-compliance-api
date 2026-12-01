package com.example.copycompliance.template.repository;

import java.util.List;

import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;

import com.example.copycompliance.template.entity.CopyTemplate;

public interface CopyTemplateRepository extends JpaRepository<CopyTemplate, Long> {

    @EntityGraph(attributePaths = "category")
    List<CopyTemplate> findByCategoryIdOrderByIdAsc(Long categoryId);

    @EntityGraph(attributePaths = "category")
    List<CopyTemplate> findAllByOrderByIdAsc();
}
