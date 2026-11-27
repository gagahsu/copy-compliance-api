package com.example.copycompliance.product.service;

import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.example.copycompliance.category.entity.Category;
import com.example.copycompliance.category.repository.CategoryRepository;
import com.example.copycompliance.common.dto.PageResponse;
import com.example.copycompliance.common.exception.NotFoundException;
import com.example.copycompliance.common.exception.ValidationException;
import com.example.copycompliance.product.dto.ProductRequest;
import com.example.copycompliance.product.dto.ProductResponse;
import com.example.copycompliance.product.entity.Product;
import com.example.copycompliance.product.repository.ProductRepository;
import com.example.copycompliance.user.entity.User;
import com.example.copycompliance.user.repository.UserRepository;

@Service
public class ProductService {

    private final ProductRepository productRepository;
    private final CategoryRepository categoryRepository;
    private final UserRepository userRepository;

    public ProductService(ProductRepository productRepository, CategoryRepository categoryRepository,
            UserRepository userRepository) {
        this.productRepository = productRepository;
        this.categoryRepository = categoryRepository;
        this.userRepository = userRepository;
    }

    /** 分頁列出商品，最新的在前面 */
    @Transactional(readOnly = true)
    public PageResponse<ProductResponse> list(int page, int size) {
        PageRequest pageable = PageRequest.of(page, size, Sort.by(Sort.Direction.DESC, "id"));
        return PageResponse.from(productRepository.findAllBy(pageable), ProductResponse::from);
    }

    @Transactional(readOnly = true)
    public ProductResponse get(Long id) {
        return ProductResponse.from(findProduct(id));
    }

    @Transactional
    public ProductResponse create(ProductRequest request, Long userId) {
        User user = userRepository.getReferenceById(userId);
        Product product = new Product(findEnabledCategory(request.categoryId()), user);
        apply(product, request);
        return ProductResponse.from(productRepository.save(product));
    }

    @Transactional
    public ProductResponse update(Long id, ProductRequest request) {
        Product product = findProduct(id);
        apply(product, request);
        return ProductResponse.from(product);
    }

    /** 給其他功能（文案生成）使用 */
    @Transactional(readOnly = true)
    public Product findProduct(Long id) {
        return productRepository.findById(id)
                .orElseThrow(() -> new NotFoundException("找不到商品 id=" + id));
    }

    private void apply(Product product, ProductRequest r) {
        product.update(findEnabledCategory(r.categoryId()), r.name().trim(), r.spec(), r.ingredients(), r.origin(),
                r.sellingPoints().stream().map(String::trim).toList(), r.channel());
    }

    private Category findEnabledCategory(Long categoryId) {
        return categoryRepository.findById(categoryId)
                .filter(Category::isEnabled)
                .orElseThrow(() -> new ValidationException("categoryId", "品類不存在或已停用"));
    }
}
