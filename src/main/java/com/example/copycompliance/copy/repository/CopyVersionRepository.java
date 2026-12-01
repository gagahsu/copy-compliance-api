package com.example.copycompliance.copy.repository;

import java.util.Collection;
import java.util.List;
import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;

import com.example.copycompliance.copy.entity.CopyVersion;

public interface CopyVersionRepository extends JpaRepository<CopyVersion, Long> {

    Optional<CopyVersion> findByCopyIdAndVersionNo(Long copyId, int versionNo);

    List<CopyVersion> findByCopyIdOrderByVersionNoAsc(Long copyId);

    /** 列表頁：多筆文案的目前版本。用 copyId 與 versionNo 組合查詢太複雜，改成先抓 id 再過濾 */
    List<CopyVersion> findByCopyIdIn(Collection<Long> copyIds);
}
