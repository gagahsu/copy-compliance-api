package com.example.copycompliance.compliance.entity;

/**
 * 檢核結果出自哪裡：
 * TEXT 文案文字、IMAGE_TEXT 商品圖上的文字、IMAGE_ELEMENT 商品圖的畫面元素（例如白袍醫師）。
 * 前端依來源決定怎麼顯示：文案可以標色、改字；圖片只能換一張圖。
 */
public enum FindingSource {
    TEXT, IMAGE_TEXT, IMAGE_ELEMENT
}
