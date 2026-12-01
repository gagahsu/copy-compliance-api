package com.example.copycompliance.copy.service;

import java.util.List;

import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;

import com.example.copycompliance.auth.config.CurrentUser;
import com.example.copycompliance.category.entity.Category;
import com.example.copycompliance.common.exception.ForbiddenException;
import com.example.copycompliance.common.exception.InvalidStateException;
import com.example.copycompliance.common.exception.NotFoundException;
import com.example.copycompliance.common.exception.ValidationException;
import com.example.copycompliance.compliance.engine.Detection;
import com.example.copycompliance.compliance.entity.ComplianceFinding;
import com.example.copycompliance.compliance.entity.ComplianceRule;
import com.example.copycompliance.compliance.repository.ComplianceFindingRepository;
import com.example.copycompliance.compliance.repository.ComplianceRuleRepository;
import com.example.copycompliance.compliance.service.ComplianceChecker;
import com.example.copycompliance.copy.dto.CopyContentRequest;
import com.example.copycompliance.copy.dto.CopyDetailResponse;
import com.example.copycompliance.copy.dto.GenerateCopyRequest;
import com.example.copycompliance.copy.dto.GeneratedCopy;
import com.example.copycompliance.copy.dto.ImportCopyRequest;
import com.example.copycompliance.copy.entity.Copy;
import com.example.copycompliance.copy.entity.CopySource;
import com.example.copycompliance.copy.entity.CopyStatus;
import com.example.copycompliance.copy.entity.CopyVersion;
import com.example.copycompliance.copy.repository.CopyRepository;
import com.example.copycompliance.copy.repository.CopyVersionRepository;
import com.example.copycompliance.product.entity.Product;
import com.example.copycompliance.product.repository.ProductRepository;
import com.example.copycompliance.template.entity.CopyTemplate;
import com.example.copycompliance.template.repository.CopyTemplateRepository;
import com.example.copycompliance.user.repository.UserRepository;

/**
 * 文案的新增、改版與檢核。
 *
 * 呼叫 LLM 可能要十幾秒，所以不把整個方法包在一個交易裡，而是用 TransactionTemplate 分段：
 * 「讀資料（交易）→ 呼叫 LLM（交易外）→ 寫結果（交易）」。
 */
@Service
public class CopyService {

    private final CopyRepository copyRepository;
    private final CopyVersionRepository versionRepository;
    private final ComplianceFindingRepository findingRepository;
    private final ComplianceRuleRepository ruleRepository;
    private final ProductRepository productRepository;
    private final CopyTemplateRepository templateRepository;
    private final UserRepository userRepository;
    private final CopyGenerator copyGenerator;
    private final ImagePromptGenerator imagePromptGenerator;
    private final ComplianceChecker complianceChecker;
    private final CopyQueryService queryService;
    private final TransactionTemplate tx;

    public CopyService(CopyRepository copyRepository, CopyVersionRepository versionRepository,
            ComplianceFindingRepository findingRepository, ComplianceRuleRepository ruleRepository,
            ProductRepository productRepository, CopyTemplateRepository templateRepository,
            UserRepository userRepository, CopyGenerator copyGenerator, ImagePromptGenerator imagePromptGenerator,
            ComplianceChecker complianceChecker, CopyQueryService queryService, TransactionTemplate tx) {
        this.copyRepository = copyRepository;
        this.versionRepository = versionRepository;
        this.findingRepository = findingRepository;
        this.ruleRepository = ruleRepository;
        this.productRepository = productRepository;
        this.templateRepository = templateRepository;
        this.userRepository = userRepository;
        this.copyGenerator = copyGenerator;
        this.imagePromptGenerator = imagePromptGenerator;
        this.complianceChecker = complianceChecker;
        this.queryService = queryService;
        this.tx = tx;
    }

    /** 依商品與模板生成文案，存成第 1 版並自動檢核 */
    public CopyDetailResponse generate(GenerateCopyRequest request, CurrentUser user) {
        // 1. 交易內：讀商品與模板，組提示詞
        CopyGenerator.Prompt prompt = tx.execute(status -> {
            Product product = findProduct(request.productId());
            CopyTemplate template = templateRepository.findById(request.templateId())
                    .orElseThrow(() -> new ValidationException("templateId", "模板不存在"));
            if (!template.isEnabled() || !template.getCategory().getId().equals(product.getCategory().getId())) {
                throw new ValidationException("templateId", "模板已停用，或不適用這個商品的品類");
            }
            return copyGenerator.buildPrompt(product, template);
        });

        // 2. 交易外：呼叫 LLM（格式錯誤會重試一次，仍失敗丟 502）
        GeneratedCopy generated = copyGenerator.generate(prompt);

        // 3. 交易內：存文案與第 1 版
        Long copyId = tx.execute(status -> createCopy(request.productId(), CopySource.GENERATED, generated.title(),
                generated.bullets(), generated.description(), request.templateId(), copyGenerator.modelName(),
                user.id()));

        // 4. 自動檢核
        return check(copyId, user);
    }

    /** 匯入廠商文案，存成第 1 版並自動檢核 */
    public CopyDetailResponse importCopy(ImportCopyRequest r, CurrentUser user) {
        Long copyId = tx.execute(status -> createCopy(r.productId(), CopySource.IMPORTED, r.title().trim(),
                r.bullets().stream().map(String::trim).toList(), r.description().trim(), null, null, user.id()));
        return check(copyId, user);
    }

    /** 新增版本（不覆寫舊版本），狀態回到 DRAFT，再自動檢核 */
    public CopyDetailResponse addVersion(Long copyId, CopyContentRequest r, CurrentUser user) {
        tx.executeWithoutResult(status -> {
            Copy copy = findEditable(copyId, user);
            int versionNo = copy.startNewVersion();
            versionRepository.save(new CopyVersion(copy, versionNo, r.title().trim(),
                    r.bullets().stream().map(String::trim).toList(), r.description().trim(), null, null));
        });
        return check(copyId, user);
    }

    /** 檢核最新版本：DRAFT → CHECKED */
    public CopyDetailResponse check(Long copyId, CurrentUser user) {
        // 1. 交易內：確認狀態，讀出全文、品類與規則
        CheckInput input = tx.execute(status -> {
            Copy copy = findEditable(copyId, user);
            copy.getStatus().check(); // 只先確認「現在可以檢核」，狀態最後才真正改變
            CopyVersion version = currentVersion(copy);
            Category category = copy.getProduct().getCategory();
            List<ComplianceRule> rules = ruleRepository.findByCategoryIdAndEnabledTrue(category.getId());
            return new CheckInput(version.getId(), version.getVersionNo(), version.fullText(), category.getName(),
                    category.getLegalSummary(), rules);
        });

        // 2. 交易外：規則比對＋語意判斷（LLM）
        List<Detection> detections = complianceChecker.check(input.fullText(), input.categoryName(),
                input.legalSummary(), input.rules());

        // 3. 交易內：存結果、改狀態
        tx.executeWithoutResult(status -> {
            Copy copy = copyRepository.findById(copyId).orElseThrow();
            if (copy.getCurrentVersion() != input.versionNo()) {
                throw new InvalidStateException("檢核期間文案已新增版本，請重新檢核");
            }
            CopyVersion version = versionRepository.getReferenceById(input.versionId());
            findingRepository.deleteByCopyVersionId(input.versionId());
            for (Detection detection : detections) {
                findingRepository.save(new ComplianceFinding(version, detection));
            }
            copy.markChecked();
        });
        return queryService.detail(copyId, user);
    }

    /**
     * 依核准的定稿產生圖文商品圖的圖片 prompt，存在該版本上。
     * 圖片會直接放標題與賣點，所以只有 APPROVED（已檢核且主管核准）才能產生；不改變文案狀態。
     */
    public CopyDetailResponse generateImagePrompt(Long copyId, CurrentUser user) {
        // 1. 交易內：確認已核准，讀定稿與品類，組提示詞
        ImagePromptInput input = tx.execute(status -> {
            Copy copy = findEditable(copyId, user);
            if (copy.getStatus() != CopyStatus.APPROVED) {
                throw new InvalidStateException("文案核准後才能產生圖文 prompt");
            }
            CopyVersion version = currentVersion(copy);
            Product product = copy.getProduct();
            return new ImagePromptInput(version.getId(), version.getVersionNo(),
                    imagePromptGenerator.buildPrompt(product.getCategory(), product.getName(), version.getTitle(),
                            version.getBullets(), version.fullText()));
        });

        // 2. 交易外：呼叫 LLM
        String imagePrompt = imagePromptGenerator.generate(input.prompt());

        // 3. 交易內：存到版本上
        tx.executeWithoutResult(status -> {
            Copy copy = copyRepository.findById(copyId).orElseThrow();
            if (copy.getCurrentVersion() != input.versionNo()) {
                throw new InvalidStateException("產生期間文案已新增版本，請重新產生");
            }
            versionRepository.findById(input.versionId()).orElseThrow().attachImagePrompt(imagePrompt);
        });
        return queryService.detail(copyId, user);
    }

    /** 產生圖片 prompt 需要的資料（在交易內讀好，交易外使用） */
    private record ImagePromptInput(Long versionId, int versionNo, ImagePromptGenerator.Prompt prompt) {
    }

    /** 檢核需要的資料（在交易內讀好，交易外使用） */
    private record CheckInput(Long versionId, int versionNo, String fullText, String categoryName,
            String legalSummary, List<ComplianceRule> rules) {
    }

    private Long createCopy(Long productId, CopySource source, String title, List<String> bullets,
            String description, Long templateId, String llmModel, Long userId) {
        Copy copy = copyRepository.save(new Copy(findProduct(productId), source, userRepository.getReferenceById(userId)));
        versionRepository.save(new CopyVersion(copy, 1, title, bullets, description, templateId, llmModel));
        return copy.getId();
    }

    private Product findProduct(Long productId) {
        return productRepository.findById(productId)
                .orElseThrow(() -> new ValidationException("productId", "商品不存在"));
    }

    /** 採購人員只能操作自己的文案，管理員可以操作全部 */
    private Copy findEditable(Long copyId, CurrentUser user) {
        Copy copy = copyRepository.findWithDetailsById(copyId)
                .orElseThrow(() -> new NotFoundException("找不到文案 id=" + copyId));
        if (!user.isAdmin() && !copy.isOwnedBy(user.id())) {
            throw new ForbiddenException("只能操作自己建立的文案");
        }
        return copy;
    }

    private CopyVersion currentVersion(Copy copy) {
        return versionRepository.findByCopyIdAndVersionNo(copy.getId(), copy.getCurrentVersion())
                .orElseThrow(() -> new NotFoundException("找不到文案版本"));
    }
}
