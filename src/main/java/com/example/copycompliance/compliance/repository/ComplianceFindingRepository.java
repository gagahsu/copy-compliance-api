package com.example.copycompliance.compliance.repository;

import java.util.Collection;
import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import com.example.copycompliance.compliance.entity.ComplianceFinding;
import com.example.copycompliance.compliance.entity.RiskLevel;

public interface ComplianceFindingRepository extends JpaRepository<ComplianceFinding, Long> {

    List<ComplianceFinding> findByCopyVersionIdOrderByStartPosAsc(Long copyVersionId);

    /** 重新檢核前，刪掉這個版本舊的結果 */
    @Modifying
    @Query("delete from ComplianceFinding f where f.copyVersion.id = :versionId")
    void deleteByCopyVersionId(@Param("versionId") Long versionId);

    /** 一次算出多個版本、各風險等級的筆數（列表頁用，避免每列各查一次） */
    @Query("""
            select f.copyVersion.id as versionId, f.riskLevel as riskLevel, count(f) as total
            from ComplianceFinding f
            where f.copyVersion.id in :versionIds
            group by f.copyVersion.id, f.riskLevel
            """)
    List<RiskCount> countByVersionIds(@Param("versionIds") Collection<Long> versionIds);

    /** countByVersionIds 的查詢結果，每列是「某版本、某等級、幾筆」 */
    interface RiskCount {
        Long getVersionId();

        RiskLevel getRiskLevel();

        Long getTotal();
    }
}
