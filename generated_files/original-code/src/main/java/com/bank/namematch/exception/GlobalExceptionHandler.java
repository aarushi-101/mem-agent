package com.bank.namematch.exception;

import com.bank.namematch.dto.ErrorResponse;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.util.UUID;
import java.util.stream.Collectors;

@RestControllerAdvice
public class GlobalExceptionHandler {
    
    private static final Logger logger = LoggerFactory.getLogger(GlobalExceptionHandler.class);
    
    @ExceptionHandler(ValidationException.class)
    public ResponseEntity<ErrorResponse> handleValidationException(ValidationException e) {
        String traceId = UUID.randomUUID().toString();
        logger.error("Validation error - TraceId: {}, Error: {}", traceId, e.getMessage());
        
        ErrorResponse errorResponse = new ErrorResponse("VALIDATION_ERROR", e.getMessage(), traceId);
        return ResponseEntity.badRequest()
                .header("X-Trace-Id", traceId)
                .body(errorResponse);
    }
    
    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ErrorResponse> handleMethodArgumentNotValidException(MethodArgumentNotValidException e) {
        String traceId = UUID.randomUUID().toString();
        String errorMessage = e.getBindingResult().getFieldErrors().stream()
                .map(FieldError::getDefaultMessage)
                .collect(Collectors.joining(", "));
        
        logger.error("Validation error - TraceId: {}, Error: {}", traceId, errorMessage);
        
        ErrorResponse errorResponse = new ErrorResponse("VALIDATION_ERROR", errorMessage, traceId);
        return ResponseEntity.badRequest()
                .header("X-Trace-Id", traceId)
                .body(errorResponse);
    }
    
    @ExceptionHandler(ExternalServiceException.class)
    public ResponseEntity<ErrorResponse> handleExternalServiceException(ExternalServiceException e) {
        String traceId = UUID.randomUUID().toString();
        logger.error("External service error - TraceId: {}, Error: {}", traceId, e.getMessage(), e);
        
        ErrorResponse errorResponse = new ErrorResponse("EXTERNAL_SERVICE_ERROR", 
                "External service call failed. Please try again later.", traceId);
        return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE)
                .header("X-Trace-Id", traceId)
                .body(errorResponse);
    }
    
    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErrorResponse> handleGenericException(Exception e) {
        String traceId = UUID.randomUUID().toString();
        logger.error("Unexpected error - TraceId: {}, Error: {}", traceId, e.getMessage(), e);
        
        ErrorResponse errorResponse = new ErrorResponse("INTERNAL_SERVER_ERROR", 
                "An unexpected error occurred. Please try again later.", traceId);
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .header("X-Trace-Id", traceId)
                .body(errorResponse);
    }
}