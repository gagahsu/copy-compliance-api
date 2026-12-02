package com.example.copycompliance.copy.controller;

import java.io.IOException;
import java.time.Duration;
import java.util.List;

import org.springframework.http.CacheControl;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RequestPart;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import com.example.copycompliance.auth.config.CurrentUser;
import com.example.copycompliance.common.dto.PageResponse;
import com.example.copycompliance.copy.dto.CopyContentRequest;
import com.example.copycompliance.copy.dto.CopyDetailResponse;
import com.example.copycompliance.copy.dto.CopySummaryResponse;
import com.example.copycompliance.copy.dto.GenerateCopyRequest;
import com.example.copycompliance.copy.dto.ImageFile;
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

    /** 上傳商品圖（multipart/form-data，欄位名稱 file）：建立有新圖片的版本並自動檢核 */
    @PostMapping(value = "/{id}/image", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @ResponseStatus(HttpStatus.CREATED)
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public CopyDetailResponse uploadImage(@PathVariable Long id, @RequestPart("file") MultipartFile file,
            @AuthenticationPrincipal Jwt jwt) throws IOException {
        return copyService.uploadImage(id, file.getBytes(), CurrentUser.from(jwt));
    }

    /** 移除商品圖：建立沒有圖片的版本並自動檢核 */
    @DeleteMapping("/{id}/image")
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public CopyDetailResponse removeImage(@PathVariable Long id, @AuthenticationPrincipal Jwt jwt) {
        return copyService.removeImage(id, CurrentUser.from(jwt));
    }

    /**
     * 取得某個版本的商品圖，直接回傳圖片本體。
     * 圖片建立後不會再改，瀏覽器可以快取；private 表示只存在使用者自己的瀏覽器
     */
    @GetMapping("/{id}/versions/{versionNo}/image")
    public ResponseEntity<byte[]> image(@PathVariable Long id, @PathVariable int versionNo,
            @AuthenticationPrincipal Jwt jwt) {
        ImageFile image = queryService.image(id, versionNo, CurrentUser.from(jwt));
        return ResponseEntity.ok()
                .contentType(MediaType.parseMediaType(image.contentType()))
                .cacheControl(CacheControl.maxAge(Duration.ofHours(1)).cachePrivate())
                .body(image.content());
    }

    /** 依核准的定稿產生圖文商品圖的圖片 prompt（僅 APPROVED） */
    @PostMapping("/{id}/image-prompt")
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public CopyDetailResponse imagePrompt(@PathVariable Long id, @AuthenticationPrincipal Jwt jwt) {
        return copyService.generateImagePrompt(id, CurrentUser.from(jwt));
    }
}
