package com.example.copycompliance.copy.dto;

/**
 * LLM 產生圖片畫面描述的輸出格式：{ "scene": "..." }
 * 只有畫面描述；要放進圖片的文字由後端從核准版本原封不動附加，不經過 LLM。
 */
public record GeneratedImagePrompt(String scene) {

    /** 資料表欄位是 TEXT，這裡限制 1500 字，避免模型回覆異常地長 */
    public boolean isValid() {
        return scene != null && !scene.isBlank() && scene.length() <= 1500;
    }
}
