package com.example.copycompliance.review.controller;

import java.nio.charset.StandardCharsets;

import org.springframework.http.ContentDisposition;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.example.copycompliance.auth.config.CurrentUser;
import com.example.copycompliance.copy.dto.CopyDetailResponse;
import com.example.copycompliance.review.dto.ExportFile;
import com.example.copycompliance.review.dto.ReviewRequest;
import com.example.copycompliance.review.service.ReviewService;

import jakarta.validation.Valid;

/** 送審、審核、匯出（路徑在 /copies/{id} 底下，照 SPEC 7.2） */
@RestController
@RequestMapping("/api/v1/copies/{id}")
public class ReviewController {

    private final ReviewService reviewService;

    public ReviewController(ReviewService reviewService) {
        this.reviewService = reviewService;
    }

    @PostMapping("/submit")
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public CopyDetailResponse submit(@PathVariable Long id, @AuthenticationPrincipal Jwt jwt) {
        return reviewService.submit(id, CurrentUser.from(jwt));
    }

    @PostMapping("/review")
    @PreAuthorize("hasAnyRole('REVIEWER', 'ADMIN')")
    public CopyDetailResponse review(@PathVariable Long id, @Valid @RequestBody ReviewRequest request,
            @AuthenticationPrincipal Jwt jwt) {
        return reviewService.review(id, request, CurrentUser.from(jwt));
    }

    /** 回傳檔案：Content-Disposition 讓瀏覽器下載而不是直接顯示 */
    @GetMapping("/export")
    public ResponseEntity<byte[]> export(@PathVariable Long id, @RequestParam(defaultValue = "txt") String format,
            @AuthenticationPrincipal Jwt jwt) {
        ExportFile file = reviewService.export(id, format, CurrentUser.from(jwt));
        return ResponseEntity.ok()
                .contentType(MediaType.parseMediaType(file.contentType()))
                .header(HttpHeaders.CONTENT_DISPOSITION, ContentDisposition.attachment()
                        .filename(file.filename(), StandardCharsets.UTF_8).build().toString())
                .body(file.content());
    }
}
