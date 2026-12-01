package com.example.copycompliance.copy.service;

import java.util.List;
import java.util.stream.Collectors;

import org.springframework.stereotype.Component;

import com.example.copycompliance.category.entity.Category;
import com.example.copycompliance.copy.dto.GeneratedImagePrompt;
import com.example.copycompliance.llm.LlmJsonCaller;
import com.example.copycompliance.llm.LlmOptions;

/**
 * 依核准的文案產生「圖文」商品圖的圖片生成 prompt，貼到 AI 繪圖工具就能一次生出含文字的商品圖。
 * 和 CopyGenerator 一樣分兩步：buildPrompt（交易內讀資料）→ generate（交易外呼叫 LLM）。
 *
 * 分工：
 * - LLM 只寫「畫面描述」（構圖、光線、文字擺放位置），風格來自品類的 imageStyleGuide。
 * - 圖片上的文字（標題、賣點）由程式從核准版本原封不動附加在最後，LLM 改不到，
 *   所以圖片裡的文字一定是已經通過檢核與主管核准的內容。
 */
@Component
public class ImagePromptGenerator {

    private final LlmJsonCaller llmJsonCaller;

    public ImagePromptGenerator(LlmJsonCaller llmJsonCaller) {
        this.llmJsonCaller = llmJsonCaller;
    }

    /** 組好的提示詞，以及要原封不動放進圖片的文字 */
    public record Prompt(String system, String user, String title, List<String> bullets) {
    }

    public Prompt buildPrompt(Category category, String productName, String title, List<String> bullets,
            String fullText) {
        String system = """
                你是電商商品圖的美術指導，負責為「%s」品類的商品撰寫 AI 圖片生成用的畫面描述。
                圖片上會放標題與賣點文字，文字內容由系統另外附加，你只負責描述畫面與文字擺放的位置。

                【圖片風格規範（同品類的圖片都要遵守，維持一致風格）】
                %s

                【必須遵守的法規】
                %s

                【撰寫原則】
                - 描述主體、構圖、背景、光線、色調、道具、鏡頭，以及標題與賣點標籤的擺放位置與字體風格。
                - 不要寫出任何要顯示的文字內容，也不要加入標語、數字或標章。
                - 不出現醫療意象（醫師、白袍、藥丸、針筒、醫院），不做身材前後對比，不暗示任何功效。
                - 用英文撰寫（圖片生成模型對英文理解較好），一段文字，不超過 120 個英文單字。

                【輸出格式】
                只輸出一個 JSON 物件，不要有任何其他文字：
                {"scene": "英文畫面描述"}
                """.formatted(category.getName(), nullToEmpty(category.getImageStyleGuide()),
                nullToEmpty(category.getLegalSummary()));
        String user = "商品名稱：" + productName + "\n\n商品文案（參考用，不要寫進畫面描述）：\n" + fullText;
        return new Prompt(system, user, title, List.copyOf(bullets));
    }

    /** 呼叫 LLM 取得畫面描述，再附加核准的文字，組成完整的圖片 prompt */
    public String generate(Prompt prompt) {
        GeneratedImagePrompt result = llmJsonCaller.call(prompt.system(), prompt.user(), LlmOptions.forGeneration(),
                GeneratedImagePrompt.class, GeneratedImagePrompt::isValid);
        return compose(result.scene().trim(), prompt.title(), prompt.bullets());
    }

    /** 畫面描述＋要原封不動顯示的文字。放在 static 方法方便單獨測試 */
    static String compose(String scene, String title, List<String> bullets) {
        String labels = bullets.stream().map(b -> "「" + b + "」").collect(Collectors.joining(" "));
        return scene + "\n\n"
                + "Render ONLY the following Traditional Chinese text in the image, exactly as written "
                + "(do not translate, change, or add any other text, numbers, logos or badges):\n"
                + "- Headline: 「" + title + "」\n"
                + "- Labels: " + labels;
    }

    private static String nullToEmpty(String s) {
        return s == null ? "" : s;
    }
}
