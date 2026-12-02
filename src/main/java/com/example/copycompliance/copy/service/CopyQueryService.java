package com.example.copycompliance.copy.service;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.example.copycompliance.auth.config.CurrentUser;
import com.example.copycompliance.common.dto.PageResponse;
import com.example.copycompliance.common.exception.ForbiddenException;
import com.example.copycompliance.common.exception.NotFoundException;
import com.example.copycompliance.compliance.entity.ComplianceFinding;
import com.example.copycompliance.compliance.entity.RiskLevel;
import com.example.copycompliance.compliance.repository.ComplianceFindingRepository;
import com.example.copycompliance.compliance.repository.ComplianceFindingRepository.RiskCount;
import com.example.copycompliance.copy.dto.CheckResult;
import com.example.copycompliance.copy.dto.CopyDetailResponse;
import com.example.copycompliance.copy.dto.CopySummaryResponse;
import com.example.copycompliance.copy.dto.FindingResponse;
import com.example.copycompliance.copy.dto.ImageFile;
import com.example.copycompliance.copy.dto.ReviewLogResponse;
import com.example.copycompliance.copy.dto.RiskSummary;
import com.example.copycompliance.copy.dto.VersionContent;
import com.example.copycompliance.copy.dto.VersionSummaryResponse;
import com.example.copycompliance.copy.entity.Copy;
import com.example.copycompliance.copy.entity.CopyImage;
import com.example.copycompliance.copy.entity.CopyStatus;
import com.example.copycompliance.copy.entity.CopyVersion;
import com.example.copycompliance.copy.repository.CopyImageRepository;
import com.example.copycompliance.copy.repository.CopyRepository;
import com.example.copycompliance.copy.repository.CopyVersionRepository;
import com.example.copycompliance.review.repository.ReviewLogRepository;
import com.example.copycompliance.user.entity.Role;

/** 文案的查詢（列表、詳情、版本紀錄）。只讀不寫 */
@Service
@Transactional(readOnly = true)
public class CopyQueryService {

    private final CopyRepository copyRepository;
    private final CopyVersionRepository versionRepository;
    private final CopyImageRepository imageRepository;
    private final ComplianceFindingRepository findingRepository;
    private final ReviewLogRepository reviewLogRepository;

    public CopyQueryService(CopyRepository copyRepository, CopyVersionRepository versionRepository,
            CopyImageRepository imageRepository, ComplianceFindingRepository findingRepository,
            ReviewLogRepository reviewLogRepository) {
        this.copyRepository = copyRepository;
        this.versionRepository = versionRepository;
        this.imageRepository = imageRepository;
        this.findingRepository = findingRepository;
        this.reviewLogRepository = reviewLogRepository;
    }

    /** 列表：採購人員只看到自己的文案；主管與管理員看到全部 */
    public PageResponse<CopySummaryResponse> list(CopyStatus status, int page, int size, CurrentUser user) {
        Long createdById = user.role() == Role.BUYER ? user.id() : null;
        Page<Copy> copies = copyRepository.search(status, createdById,
                PageRequest.of(page, size, Sort.by(Sort.Direction.DESC, "updatedAt")));

        // 找出每筆文案的「目前版本」
        List<Long> copyIds = copies.getContent().stream().map(Copy::getId).toList();
        Map<Long, CopyVersion> currentVersions = new HashMap<>();
        if (!copyIds.isEmpty()) {
            for (CopyVersion v : versionRepository.findByCopyIdIn(copyIds)) {
                if (v.getVersionNo() == v.getCopy().getCurrentVersion()) {
                    currentVersions.put(v.getCopy().getId(), v);
                }
            }
        }
        Map<Long, RiskSummary> summaries = summariesOf(
                currentVersions.values().stream().map(CopyVersion::getId).toList());

        return PageResponse.from(copies, copy -> {
            CopyVersion version = currentVersions.get(copy.getId());
            return new CopySummaryResponse(copy.getId(), copy.getProduct().getId(), copy.getProduct().getName(),
                    copy.getSource(), copy.getStatus(), copy.getCurrentVersion(),
                    version == null ? null : version.getTitle(), copy.getCreatedBy().getName(), copy.getUpdatedAt(),
                    version == null ? RiskSummary.EMPTY : summaries.getOrDefault(version.getId(), RiskSummary.EMPTY));
        });
    }

    /** 詳情：最新版本、檢核結果、審核紀錄 */
    public CopyDetailResponse detail(Long copyId, CurrentUser user) {
        Copy copy = findViewable(copyId, user);
        CopyVersion version = versionRepository.findByCopyIdAndVersionNo(copyId, copy.getCurrentVersion())
                .orElseThrow(() -> new NotFoundException("找不到文案版本"));

        CheckResult check = null;
        if (copy.getStatus() != CopyStatus.DRAFT) {
            List<ComplianceFinding> findings = findingRepository.findByCopyVersionIdOrderByStartPosAsc(version.getId());
            RiskSummary summary = RiskSummary.of(findings);
            boolean submittable = copy.getStatus() == CopyStatus.CHECKED && summary.high() == 0;
            check = new CheckResult(summary, submittable, findings.stream().map(FindingResponse::from).toList());
        }
        List<ReviewLogResponse> logs = reviewLogRepository.findByCopyIdOrderByIdDesc(copyId).stream()
                .map(ReviewLogResponse::from).toList();

        return new CopyDetailResponse(copy.getId(), copy.getProduct().getId(), copy.getProduct().getName(),
                copy.getSource(), copy.getStatus(), VersionContent.from(version), check, logs);
    }

    /** 所有版本（舊到新），附各版本的風險筆數 */
    public List<VersionSummaryResponse> versions(Long copyId, CurrentUser user) {
        findViewable(copyId, user);
        List<CopyVersion> versions = versionRepository.findByCopyIdOrderByVersionNoAsc(copyId);
        Map<Long, RiskSummary> summaries = summariesOf(versions.stream().map(CopyVersion::getId).toList());
        return versions.stream()
                .map(v -> new VersionSummaryResponse(VersionContent.from(v),
                        summaries.getOrDefault(v.getId(), RiskSummary.EMPTY)))
                .toList();
    }

    /** 某個版本附的商品圖；可見範圍和文案詳情相同 */
    public ImageFile image(Long copyId, int versionNo, CurrentUser user) {
        findViewable(copyId, user);
        CopyVersion version = versionRepository.findByCopyIdAndVersionNo(copyId, versionNo)
                .orElseThrow(() -> new NotFoundException("找不到文案版本"));
        if (!version.hasImage()) {
            throw new NotFoundException("這個版本沒有圖片");
        }
        CopyImage image = imageRepository.findById(version.getImageId()).orElseThrow();
        return new ImageFile(image.getContentType(), image.getContent());
    }

    private Copy findViewable(Long copyId, CurrentUser user) {
        Copy copy = copyRepository.findWithDetailsById(copyId)
                .orElseThrow(() -> new NotFoundException("找不到文案 id=" + copyId));
        if (user.role() == Role.BUYER && !copy.isOwnedBy(user.id())) {
            throw new ForbiddenException("只能查看自己建立的文案");
        }
        return copy;
    }

    /** 版本 id → 風險筆數 */
    private Map<Long, RiskSummary> summariesOf(List<Long> versionIds) {
        if (versionIds.isEmpty()) {
            return Map.of();
        }
        Map<Long, List<RiskCount>> grouped = findingRepository.countByVersionIds(versionIds).stream()
                .collect(Collectors.groupingBy(RiskCount::getVersionId));
        Map<Long, RiskSummary> result = new HashMap<>();
        grouped.forEach((versionId, counts) -> result.put(versionId, new RiskSummary(
                totalOf(counts, RiskLevel.HIGH), totalOf(counts, RiskLevel.MEDIUM), totalOf(counts, RiskLevel.HINT))));
        return result;
    }

    private static long totalOf(List<RiskCount> counts, RiskLevel level) {
        return counts.stream().filter(c -> c.getRiskLevel() == level).mapToLong(RiskCount::getTotal).sum();
    }
}
