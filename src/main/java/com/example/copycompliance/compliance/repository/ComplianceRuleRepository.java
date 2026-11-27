package com.example.copycompliance.compliance.repository;

import java.util.List;
import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;

import com.example.copycompliance.compliance.entity.ComplianceRule;

public interface ComplianceRuleRepository extends JpaRepository<ComplianceRule, Long> {

    /** 檢核時用：某品類所有啟用中的規則 */
    List<ComplianceRule> findByCategoryIdAndEnabledTrue(Long categoryId);

    /** 後台列表用：某品類的所有規則（含停用） */
    List<ComplianceRule> findByCategoryIdOrderByRuleCodeAsc(Long categoryId);

    List<ComplianceRule> findAllByOrderByRuleCodeAsc();

    Optional<ComplianceRule> findByRuleCode(String ruleCode);
}
