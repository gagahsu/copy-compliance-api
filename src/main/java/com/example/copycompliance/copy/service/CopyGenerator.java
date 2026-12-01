package com.example.copycompliance.copy.service;

import java.util.List;
import java.util.stream.Collectors;

import org.springframework.stereotype.Component;

import com.example.copycompliance.category.entity.Category;
import com.example.copycompliance.copy.dto.GeneratedCopy;
import com.example.copycompliance.llm.LlmClient;
import com.example.copycompliance.llm.LlmJsonCaller;
import com.example.copycompliance.llm.LlmOptions;
import com.example.copycompliance.product.entity.Product;
import com.example.copycompliance.template.entity.CopyTemplate;
import com.example.copycompliance.template.service.TemplateRenderer;

/**
 * 依模板與商品資料呼叫 LLM 生成文案。分成兩步：
 * 1. buildPrompt：組出提示詞（需要讀資料庫裡的品類與模板）
 * 2. generate：呼叫 LLM（可能要等十幾秒，不要在資料庫交易裡做）
 *
 * 品牌規範、法規摘要與範例文案都來自資料庫，程式裡沒有寫死任何品類內容。
 * 送給 LLM 的只有商品與文案內容，不含使用者個資。
 */
@Component
public class CopyGenerator {

    private final LlmJsonCaller llmJsonCaller;
    private final LlmClient llmClient;
    private final TemplateRenderer templateRenderer;

    public CopyGenerator(LlmJsonCaller llmJsonCaller, LlmClient llmClient, TemplateRenderer templateRenderer) {
        this.llmJsonCaller = llmJsonCaller;
        this.llmClient = llmClient;
        this.templateRenderer = templateRenderer;
    }

    /** 組好的提示詞 */
    public record Prompt(String system, String user) {
    }

    public Prompt buildPrompt(Product product, CopyTemplate template) {
        String system = buildSystemPrompt(product.getCategory(), template.getFewShotExamples());
        String user = templateRenderer.render(template.getTemplateBody(), product);
        return new Prompt(system, user);
    }

    public GeneratedCopy generate(Prompt prompt) {
        return llmJsonCaller.call(prompt.system(), prompt.user(), LlmOptions.forGeneration(), GeneratedCopy.class,
                GeneratedCopy::isValid);
    }

    /** 記錄在文案版本上，之後可以追查是哪個模型生成的 */
    public String modelName() {
        return llmClient.modelName();
    }

    private String buildSystemPrompt(Category category, List<String> examples) {
        String exampleText = examples.stream()
                .map(example -> "---\n" + example)
                .collect(Collectors.joining("\n"));
        return """
                你是電商商品文案撰寫助理，負責撰寫「%s」品類的商品文案。

                【品牌規範】
                %s

                【必須遵守的法規】
                %s

                【範例文案（參考語氣與結構，不要照抄內容）】
                %s

                【輸出格式】
                只輸出一個 JSON 物件，不要有任何其他文字：
                {"title": "標題", "bullets": ["賣點1", "賣點2", "賣點3"], "description": "描述"}
                bullets 必須剛好三個。
                """.formatted(category.getName(), nullToEmpty(category.getBrandGuide()),
                nullToEmpty(category.getLegalSummary()), exampleText);
    }

    private static String nullToEmpty(String s) {
        return s == null ? "" : s;
    }
}
