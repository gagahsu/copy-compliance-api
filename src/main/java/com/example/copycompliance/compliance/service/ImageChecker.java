package com.example.copycompliance.compliance.service;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;

import org.springframework.stereotype.Component;

import com.example.copycompliance.compliance.engine.Detection;
import com.example.copycompliance.compliance.entity.Detector;
import com.example.copycompliance.compliance.entity.RiskLevel;
import com.example.copycompliance.llm.LlmImage;
import com.example.copycompliance.llm.LlmJsonCaller;
import com.example.copycompliance.llm.LlmOptions;

/**
 * 商品圖檢核（SPEC 5.1 第 8 步）：請看得懂圖片的 LLM 一次做兩件事——
 * 1. 把圖上的文字讀出來（之後由呼叫端用規則比對＋語意判斷檢核，和文案文字同一套）
 * 2. 依品類的「圖片檢核規範」找出違規的畫面元素（例如白袍醫師、身材前後對比）
 *
 * 和 SemanticChecker 一樣不碰資料庫：資料由呼叫端傳入，結果由呼叫端儲存。
 */
@Component
public class ImageChecker {

    private static final Set<String> ALLOWED_LEVELS = Set.of("HIGH", "MEDIUM", "HINT");
    private static final int MAX_TEXT_LENGTH = 2000;

    private final LlmJsonCaller llmJsonCaller;

    public ImageChecker(LlmJsonCaller llmJsonCaller) {
        this.llmJsonCaller = llmJsonCaller;
    }

    /** LLM 回覆格式 */
    public record VisionResult(String text, List<VisionElement> elements) {
    }

    public record VisionElement(String element, String riskLevel, String legalBasis, String reason, String suggestion) {
    }

    /**
     * 檢核結果。
     *
     * @param text     圖上的文字（沒有文字為空字串）
     * @param elements 違規畫面元素，沒有位置（start、end 都是 0）
     */
    public record Result(String text, List<Detection> elements) {
    }

    public Result check(LlmImage image, String categoryName, String imageCheckGuide) {
        String guide = imageCheckGuide == null || imageCheckGuide.isBlank()
                ? "（這個品類沒有圖片檢核規範，elements 一律回傳空陣列）"
                : imageCheckGuide;
        String systemPrompt = """
                你是「%s」品類的廣告圖片審查員。請看使用者提供的商品圖，完成兩件事：
                1. 把圖上所有文字一字不差抄下來，依閱讀順序每行一段，用 \\n 分隔；不要翻譯、不要改字、不要補字。沒有文字就回傳空字串。
                2. 依照下列【圖片檢核規範】，找出圖中出現的違規畫面元素。規範沒有列出的東西不用回報；看不清楚的不要猜。

                【圖片檢核規範】（每行一項：畫面元素｜風險等級｜條文依據｜理由）
                %s

                【輸出格式】
                只輸出一個 JSON 物件，不要有其他文字：
                {"text": "圖上文字", "elements": [{"element": "用中文描述看到的東西", "riskLevel": "HIGH|MEDIUM|HINT", "legalBasis": "條文依據", "reason": "理由", "suggestion": "怎麼換圖"}]}
                沒有違規元素就回傳 "elements": []。
                """.formatted(categoryName, guide);
        String userPrompt = "請檢核這張商品圖。";

        VisionResult result = llmJsonCaller.call(systemPrompt, userPrompt, image, LlmOptions.forCheck(),
                VisionResult.class, r -> r.text() != null && r.elements() != null);
        return new Result(cut(result.text().strip(), MAX_TEXT_LENGTH), toDetections(result.elements()));
    }

    /** 驗證每一筆畫面元素。欄位不完整、等級不合法的直接丟棄 */
    List<Detection> toDetections(List<VisionElement> elements) {
        List<Detection> detections = new ArrayList<>();
        for (VisionElement e : elements) {
            if (e == null || isBlank(e.element()) || e.riskLevel() == null || !ALLOWED_LEVELS.contains(e.riskLevel())
                    || isBlank(e.legalBasis()) || isBlank(e.reason())) {
                continue;
            }
            detections.add(new Detection(null, Detector.LLM, cut(e.element(), 300), 0, 0,
                    RiskLevel.valueOf(e.riskLevel()), cut(e.legalBasis(), 100), cut(e.reason(), 300),
                    e.suggestion() == null ? null : cut(e.suggestion(), 500)));
        }
        return detections;
    }

    private static boolean isBlank(String s) {
        return s == null || s.isBlank();
    }

    private static String cut(String s, int max) {
        return s.length() <= max ? s : s.substring(0, max);
    }
}
