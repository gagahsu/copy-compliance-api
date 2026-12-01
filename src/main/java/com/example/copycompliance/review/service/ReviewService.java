package com.example.copycompliance.review.service;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.example.copycompliance.auth.config.CurrentUser;
import com.example.copycompliance.common.exception.ForbiddenException;
import com.example.copycompliance.common.exception.HighRiskExistsException;
import com.example.copycompliance.common.exception.InvalidStateException;
import com.example.copycompliance.common.exception.NotFoundException;
import com.example.copycompliance.common.exception.ValidationException;
import com.example.copycompliance.compliance.entity.RiskLevel;
import com.example.copycompliance.compliance.repository.ComplianceFindingRepository;
import com.example.copycompliance.copy.dto.CopyDetailResponse;
import com.example.copycompliance.copy.entity.Copy;
import com.example.copycompliance.copy.entity.CopyStatus;
import com.example.copycompliance.copy.entity.CopyVersion;
import com.example.copycompliance.copy.repository.CopyRepository;
import com.example.copycompliance.copy.repository.CopyVersionRepository;
import com.example.copycompliance.copy.service.CopyQueryService;
import com.example.copycompliance.review.dto.ExportFile;
import com.example.copycompliance.review.dto.ReviewRequest;
import com.example.copycompliance.review.entity.ReviewAction;
import com.example.copycompliance.review.entity.ReviewLog;
import com.example.copycompliance.review.repository.ReviewLogRepository;
import com.example.copycompliance.user.entity.Role;
import com.example.copycompliance.user.repository.UserRepository;

/** 送審、審核、匯出 */
@Service
public class ReviewService {

    private final CopyRepository copyRepository;
    private final CopyVersionRepository versionRepository;
    private final ComplianceFindingRepository findingRepository;
    private final ReviewLogRepository reviewLogRepository;
    private final UserRepository userRepository;
    private final CopyQueryService queryService;
    private final CopyExporter exporter;

    public ReviewService(CopyRepository copyRepository, CopyVersionRepository versionRepository,
            ComplianceFindingRepository findingRepository, ReviewLogRepository reviewLogRepository,
            UserRepository userRepository, CopyQueryService queryService, CopyExporter exporter) {
        this.copyRepository = copyRepository;
        this.versionRepository = versionRepository;
        this.findingRepository = findingRepository;
        this.reviewLogRepository = reviewLogRepository;
        this.userRepository = userRepository;
        this.queryService = queryService;
        this.exporter = exporter;
    }

    /** 送審：CHECKED → SUBMITTED，最新版本有 HIGH 時拒絕（422） */
    @Transactional
    public CopyDetailResponse submit(Long copyId, CurrentUser user) {
        Copy copy = findCopy(copyId);
        if (!user.isAdmin() && !copy.isOwnedBy(user.id())) {
            throw new ForbiddenException("只能送審自己建立的文案");
        }
        copy.getStatus().submit(); // 先檢查狀態，不合法會丟 409
        CopyVersion version = currentVersion(copy);
        boolean hasHigh = findingRepository.findByCopyVersionIdOrderByStartPosAsc(version.getId()).stream()
                .anyMatch(f -> f.getRiskLevel() == RiskLevel.HIGH);
        if (hasHigh) {
            throw new HighRiskExistsException("仍有高風險詞句，需修改後才能送審");
        }
        copy.submit();
        return queryService.detail(copyId, user);
    }

    /** 核准或退回。退回必須填寫理由 */
    @Transactional
    public CopyDetailResponse review(Long copyId, ReviewRequest request, CurrentUser user) {
        Copy copy = findCopy(copyId);
        String comment = request.comment() == null ? null : request.comment().trim();
        if (request.action() == ReviewAction.REJECT) {
            if (comment == null || comment.isEmpty()) {
                throw new ValidationException("comment", "退回時必須填寫理由");
            }
            copy.reject();
        } else {
            copy.approve();
        }
        reviewLogRepository.save(new ReviewLog(copy, userRepository.getReferenceById(user.id()), request.action(),
                comment == null || comment.isEmpty() ? null : comment));
        return queryService.detail(copyId, user);
    }

    /** 匯出定稿：只有 APPROVED 可以匯出 */
    @Transactional(readOnly = true)
    public ExportFile export(Long copyId, String format, CurrentUser user) {
        Copy copy = findCopy(copyId);
        if (user.role() == Role.BUYER && !copy.isOwnedBy(user.id())) {
            throw new ForbiddenException("只能匯出自己建立的文案");
        }
        if (copy.getStatus() != CopyStatus.APPROVED) {
            throw new InvalidStateException("文案狀態為 " + copy.getStatus() + "，只有已核准的文案可以匯出");
        }
        CopyVersion version = currentVersion(copy);
        String productName = copy.getProduct().getName();
        return switch (format) {
            case "txt" -> exporter.toTxt(copyId, productName, version);
            case "csv" -> exporter.toCsv(copyId, productName, version);
            default -> throw new ValidationException("format", "格式只能是 txt 或 csv");
        };
    }

    private Copy findCopy(Long copyId) {
        return copyRepository.findWithDetailsById(copyId)
                .orElseThrow(() -> new NotFoundException("找不到文案 id=" + copyId));
    }

    private CopyVersion currentVersion(Copy copy) {
        return versionRepository.findByCopyIdAndVersionNo(copy.getId(), copy.getCurrentVersion())
                .orElseThrow(() -> new NotFoundException("找不到文案版本"));
    }
}
