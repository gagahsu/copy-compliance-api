package com.example.copycompliance.review.dto;

/** 匯出的檔案內容 */
public record ExportFile(String filename, String contentType, byte[] content) {
}
