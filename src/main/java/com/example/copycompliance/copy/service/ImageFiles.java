package com.example.copycompliance.copy.service;

/**
 * 判斷上傳的檔案是不是我們接受的圖片。
 *
 * 不相信檔名或瀏覽器送來的 Content-Type（使用者可以隨便改），而是看檔案開頭的幾個位元組（magic number）：
 * 每種圖片格式的開頭都是固定的。
 */
public final class ImageFiles {

    /** 單張圖片上限 5 MB（SPEC 4 copy_images） */
    public static final int MAX_BYTES = 5 * 1024 * 1024;

    private ImageFiles() {
    }

    /** @return image/jpeg、image/png 或 image/webp；都不是時回傳 null */
    public static String detectContentType(byte[] data) {
        if (startsWith(data, 0, 0xFF, 0xD8, 0xFF)) {
            return "image/jpeg";
        }
        if (startsWith(data, 0, 0x89, 'P', 'N', 'G', 0x0D, 0x0A, 0x1A, 0x0A)) {
            return "image/png";
        }
        // WebP：開頭是 "RIFF"，第 8～11 個位元組是 "WEBP"
        if (startsWith(data, 0, 'R', 'I', 'F', 'F') && startsWith(data, 8, 'W', 'E', 'B', 'P')) {
            return "image/webp";
        }
        return null;
    }

    private static boolean startsWith(byte[] data, int offset, int... expected) {
        if (data == null || data.length < offset + expected.length) {
            return false;
        }
        for (int i = 0; i < expected.length; i++) {
            if ((data[offset + i] & 0xFF) != expected[i]) {
                return false;
            }
        }
        return true;
    }
}
