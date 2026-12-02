package com.example.copycompliance.copy;

import static org.assertj.core.api.Assertions.assertThat;

import java.nio.charset.StandardCharsets;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import com.example.copycompliance.copy.service.ImageFiles;

/** 圖片格式由檔案開頭的位元組判斷，不看檔名 */
class ImageFilesTest {

    @Test
    @DisplayName("認得 JPEG、PNG、WebP 的開頭")
    void detect() {
        assertThat(ImageFiles.detectContentType(bytes(0xFF, 0xD8, 0xFF, 0xE0, 0x00))).isEqualTo("image/jpeg");
        assertThat(ImageFiles.detectContentType(bytes(0x89, 'P', 'N', 'G', 0x0D, 0x0A, 0x1A, 0x0A, 0x00)))
                .isEqualTo("image/png");
        assertThat(ImageFiles.detectContentType("RIFF\0\0\0\0WEBPVP8 ".getBytes(StandardCharsets.ISO_8859_1)))
                .isEqualTo("image/webp");
    }

    @Test
    @DisplayName("其他檔案（例如改了副檔名的文字檔）、太短的檔案、空檔案都回傳 null")
    void reject() {
        assertThat(ImageFiles.detectContentType("<script>alert(1)</script>".getBytes(StandardCharsets.UTF_8))).isNull();
        assertThat(ImageFiles.detectContentType(bytes(0xFF, 0xD8))).isNull();
        assertThat(ImageFiles.detectContentType("RIFF\0\0\0\0WAVE".getBytes(StandardCharsets.ISO_8859_1))).isNull();
        assertThat(ImageFiles.detectContentType(new byte[0])).isNull();
    }

    private static byte[] bytes(int... values) {
        byte[] result = new byte[values.length];
        for (int i = 0; i < values.length; i++) {
            result[i] = (byte) values[i];
        }
        return result;
    }
}
