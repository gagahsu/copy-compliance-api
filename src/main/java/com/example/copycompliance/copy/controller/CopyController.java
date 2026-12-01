package com.example.copycompliance.copy.controller;

import java.util.List;

import org.springframework.http.HttpStatus;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import com.example.copycompliance.auth.config.CurrentUser;
import com.example.copycompliance.common.dto.PageResponse;
import com.example.copycompliance.copy.dto.CopyContentRequest;
import com.example.copycompliance.copy.dto.CopyDetailResponse;
import com.example.copycompliance.copy.dto.CopySummaryResponse;
import com.example.copycompliance.copy.dto.GenerateCopyRequest;
import com.example.copycompliance.copy.dto.ImportCopyRequest;
import com.example.copycompliance.copy.dto.VersionSummaryResponse;
import com.example.copycompliance.copy.entity.CopyStatus;
import com.example.copycompliance.copy.service.CopyQueryService;
import com.example.copycompliance.copy.service.CopyService;

import jakarta.validation.Valid;

/** 文案 API（SPEC 7.2）。送審、審核、匯出在 ReviewController */
@RestController
@RequestMapping("/api/v1/copies")
public class CopyController {

    private final CopyService copyService;
    private final CopyQueryService queryService;

    public CopyController(CopyService copyService, CopyQueryService queryService) {
        this.copyService = copyService;
        this.queryService = queryService;
    }

    @GetMapping
    public PageResponse<CopySummaryResponse> list(@RequestParam(required = false) CopyStatus status,
            @RequestParam(defaultValue = "0") int page, @RequestParam(defaultValue = "20") int size,
            @AuthenticationPrincipal Jwt jwt) {
        return queryService.list(status, page, Math.min(size, 100), CurrentUser.from(jwt));
    }

    @GetMapping("/{id}")
    public CopyDetailResponse detail(@PathVariable Long id, @AuthenticationPrincipal Jwt jwt) {
        return queryService.detail(id, CurrentUser.from(jwt));
    }

    @GetMapping("/{id}/versions")
    public List<VersionSummaryResponse> versions(@PathVariable Long id, @AuthenticationPrincipal Jwt jwt) {
        return queryService.versions(id, CurrentUser.from(jwt));
    }

    @PostMapping("/generate")
    @ResponseStatus(HttpStatus.CREATED)
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public CopyDetailResponse generate(@Valid @RequestBody GenerateCopyRequest request, @AuthenticationPrincipal Jwt jwt) {
        return copyService.generate(request, CurrentUser.from(jwt));
    }

    @PostMapping("/import")
    @ResponseStatus(HttpStatus.CREATED)
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public CopyDetailResponse importCopy(@Valid @RequestBody ImportCopyRequest request, @AuthenticationPrincipal Jwt jwt) {
        return copyService.importCopy(request, CurrentUser.from(jwt));
    }

    @PostMapping("/{id}/check")
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public CopyDetailResponse check(@PathVariable Long id, @AuthenticationPrincipal Jwt jwt) {
        return copyService.check(id, CurrentUser.from(jwt));
    }

    @PostMapping("/{id}/versions")
    @ResponseStatus(HttpStatus.CREATED)
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public CopyDetailResponse addVersion(@PathVariable Long id, @Valid @RequestBody CopyContentRequest request,
            @AuthenticationPrincipal Jwt jwt) {
        return copyService.addVersion(id, request, CurrentUser.from(jwt));
    }

    /** 依核准的定稿產生圖文商品圖的圖片 prompt（僅 APPROVED） */
    @PostMapping("/{id}/image-prompt")
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public CopyDetailResponse imagePrompt(@PathVariable Long id, @AuthenticationPrincipal Jwt jwt) {
        return copyService.generateImagePrompt(id, CurrentUser.from(jwt));
    }
}
