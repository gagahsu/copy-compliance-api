package com.example.copycompliance.common.exception;

import java.util.LinkedHashMap;
import java.util.Map;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.multipart.MaxUploadSizeExceededException;
import org.springframework.web.multipart.MultipartException;
import org.springframework.web.multipart.support.MissingServletRequestPartException;
import org.springframework.web.servlet.resource.NoResourceFoundException;

/**
 * 把所有例外轉成 SPEC 定義的錯誤格式。Controller 和 Service 只要丟例外，不用自己組錯誤回應。
 */
@RestControllerAdvice
public class GlobalExceptionHandler {

    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);

    /** 我們自己丟出的例外（NotFoundException、InvalidStateException…） */
    @ExceptionHandler(ApiException.class)
    public ResponseEntity<ErrorResponse> handleApi(ApiException ex) {
        ErrorCode code = ex.getErrorCode();
        return ResponseEntity.status(code.getStatus())
                .body(ErrorResponse.of(code, ex.getMessage(), ex.getDetails()));
    }

    /** @Valid 驗證失敗：details 列出每個欄位的錯誤訊息 */
    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ErrorResponse> handleValidation(MethodArgumentNotValidException ex) {
        Map<String, Object> details = new LinkedHashMap<>();
        for (FieldError error : ex.getBindingResult().getFieldErrors()) {
            details.putIfAbsent(error.getField(), error.getDefaultMessage());
        }
        return badRequest("欄位驗證失敗", details);
    }

    /** JSON 格式錯誤、參數型別錯誤、缺少必要參數 */
    @ExceptionHandler({ HttpMessageNotReadableException.class, MethodArgumentTypeMismatchException.class,
            MissingServletRequestParameterException.class })
    public ResponseEntity<ErrorResponse> handleBadRequest(Exception ex) {
        return badRequest("請求格式錯誤", Map.of());
    }

    /** multipart 少了 file 欄位，或內容不是 multipart */
    @ExceptionHandler({ MissingServletRequestPartException.class, MultipartException.class })
    public ResponseEntity<ErrorResponse> handleMultipart(Exception ex) {
        if (ex instanceof MaxUploadSizeExceededException) {
            return badRequest("檔案太大，圖片不可超過 5 MB", Map.of("file", "圖片不可超過 5 MB"));
        }
        return badRequest("請選擇要上傳的檔案", Map.of("file", "請選擇要上傳的檔案"));
    }

    /** 網址不存在 */
    @ExceptionHandler(NoResourceFoundException.class)
    public ResponseEntity<ErrorResponse> handleNoResource(NoResourceFoundException ex) {
        ErrorCode code = ErrorCode.NOT_FOUND;
        return ResponseEntity.status(code.getStatus()).body(ErrorResponse.of(code, "找不到這個網址"));
    }

    /** @PreAuthorize 角色不符 */
    @ExceptionHandler(AccessDeniedException.class)
    public ResponseEntity<ErrorResponse> handleAccessDenied(AccessDeniedException ex) {
        ErrorCode code = ErrorCode.FORBIDDEN;
        return ResponseEntity.status(code.getStatus()).body(ErrorResponse.of(code, "沒有權限執行這個操作"));
    }

    /** 其他沒預料到的錯誤：記錄 log，但不把內部細節回給前端 */
    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErrorResponse> handleOthers(Exception ex) {
        log.error("未預期的錯誤", ex);
        ErrorCode code = ErrorCode.INTERNAL_ERROR;
        return ResponseEntity.status(code.getStatus()).body(ErrorResponse.of(code, "系統發生錯誤，請稍後再試"));
    }

    private ResponseEntity<ErrorResponse> badRequest(String message, Map<String, Object> details) {
        ErrorCode code = ErrorCode.VALIDATION_ERROR;
        return ResponseEntity.status(code.getStatus()).body(ErrorResponse.of(code, message, details));
    }
}
