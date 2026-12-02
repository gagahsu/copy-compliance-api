package com.example.copycompliance.copy.dto;

/** 回傳給前端的圖片本體與格式（Controller 用它設定 Content-Type） */
public record ImageFile(String contentType, byte[] content) {
}
