package com.example.copycompliance.copy.repository;

import org.springframework.data.jpa.repository.JpaRepository;

import com.example.copycompliance.copy.entity.CopyImage;

public interface CopyImageRepository extends JpaRepository<CopyImage, Long> {
}
