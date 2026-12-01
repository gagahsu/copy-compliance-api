package com.example.copycompliance.template.service;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.stream.Collectors;

import org.springframework.stereotype.Component;

import com.example.copycompliance.product.entity.Product;

/**
 * 把模板裡的 {{name}} 等佔位符換成商品資料。
 * 使用者只填表單，提示詞由模板組出來，所以不需要會寫提示詞，產出的格式也一致。
 */
@Component
public class TemplateRenderer {

    public String render(String templateBody, Product product) {
        Map<String, String> values = new LinkedHashMap<>();
        values.put("name", product.getName());
        values.put("spec", product.getSpec());
        values.put("ingredients", product.getIngredients());
        values.put("origin", product.getOrigin());
        values.put("sellingPoints", product.getSellingPoints().stream()
                .map(point -> "- " + point)
                .collect(Collectors.joining("\n")));
        values.put("channel", product.getChannel());

        String result = templateBody;
        for (Map.Entry<String, String> entry : values.entrySet()) {
            String value = entry.getValue() == null || entry.getValue().isBlank() ? "（未提供）" : entry.getValue();
            result = result.replace("{{" + entry.getKey() + "}}", value);
        }
        return result;
    }
}
