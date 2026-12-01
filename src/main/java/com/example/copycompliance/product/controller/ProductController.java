package com.example.copycompliance.product.controller;

import org.springframework.http.HttpStatus;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import com.example.copycompliance.auth.config.CurrentUser;
import com.example.copycompliance.common.dto.PageResponse;
import com.example.copycompliance.product.dto.ProductRequest;
import com.example.copycompliance.product.dto.ProductResponse;
import com.example.copycompliance.product.service.ProductService;

import jakarta.validation.Valid;

/** 商品 API。ADMIN 可以做所有操作，所以每個角色條件都包含 ADMIN */
@RestController
@RequestMapping("/api/v1/products")
public class ProductController {

    private final ProductService productService;

    public ProductController(ProductService productService) {
        this.productService = productService;
    }

    /** GET /api/v1/products?page=0&size=20：所有角色 */
    @GetMapping
    public PageResponse<ProductResponse> list(@RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "20") int size) {
        return productService.list(page, Math.min(size, 100));
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public ProductResponse create(@Valid @RequestBody ProductRequest request, @AuthenticationPrincipal Jwt jwt) {
        return productService.create(request, CurrentUser.from(jwt).id());
    }

    @GetMapping("/{id}")
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public ProductResponse get(@PathVariable Long id) {
        return productService.get(id);
    }

    @PutMapping("/{id}")
    @PreAuthorize("hasAnyRole('BUYER', 'ADMIN')")
    public ProductResponse update(@PathVariable Long id, @Valid @RequestBody ProductRequest request) {
        return productService.update(id, request);
    }
}
