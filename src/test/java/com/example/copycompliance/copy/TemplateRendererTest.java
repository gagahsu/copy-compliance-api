package com.example.copycompliance.copy;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import com.example.copycompliance.product.entity.Product;
import com.example.copycompliance.template.service.TemplateRenderer;

class TemplateRendererTest {

    @Test
    @DisplayName("佔位符換成商品資料，賣點逐行列出，空白欄位顯示（未提供）")
    void render() {
        Product product = new Product(null, null);
        product.update(null, "冷泡烏龍茶包", "3g x 20 入", null, "台灣", List.of("冷泡 4 小時", "高山茶"), "電商");

        String result = new TemplateRenderer().render("品名：{{name}}\n成分：{{ingredients}}\n{{sellingPoints}}", product);

        assertThat(result).isEqualTo("品名：冷泡烏龍茶包\n成分：（未提供）\n- 冷泡 4 小時\n- 高山茶");
    }
}
