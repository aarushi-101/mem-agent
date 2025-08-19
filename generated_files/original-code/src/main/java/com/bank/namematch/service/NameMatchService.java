package com.bank.namematch.service;

import com.bank.namematch.dto.ExternalNameMatchResponse;
import com.bank.namematch.dto.NameMatchRequest;
import com.bank.namematch.dto.NameMatchResponse;
import com.bank.namematch.exception.ValidationException;
import com.bank.namematch.model.MatchCategory;
import com.bank.namematch.model.NameMatchRecord;
import com.bank.namematch.model.RecommendedAction;
import com.bank.namematch.repository.NameMatchRecordRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.UUID;

@Service
@Transactional
public class NameMatchService {
    
    private static final Logger logger = LoggerFactory.getLogger(NameMatchService.class);
    
    private final ExternalNameMatchService externalNameMatchService;
    private final NameMatchRecordRepository nameMatchRecordRepository;
    
    public NameMatchService(ExternalNameMatchService externalNameMatchService,
                           NameMatchRecordRepository nameMatchRecordRepository) {
        this.externalNameMatchService = externalNameMatchService;
        this.nameMatchRecordRepository = nameMatchRecordRepository;
    }
    
    public NameMatchResponse processNameMatch(NameMatchRequest request) {
        String traceId = UUID.randomUUID().toString();
        String contextId = UUID.randomUUID().toString();
        
        String maskedSourceName = maskPII(request.getSourceName());
        String maskedTargetName = maskPII(request.getTargetName());
        
        logger.info("Processing name match request - TraceId: {}, ContextId: {}, SourceName: {}, TargetName: {}, ClientId: {}", 
                   traceId, contextId, maskedSourceName, maskedTargetName, request.getClientId());
        
        validateRequest(request);
        
        String cleanedSourceName = cleanName(request.getSourceName());
        String cleanedTargetName = cleanName(request.getTargetName());
        String clientId = request.getClientId() != null ? request.getClientId() : "DEFAULT";
        
        try {
            ExternalNameMatchResponse externalResponse = externalNameMatchService.callExternalNameMatchService(
                    cleanedSourceName, cleanedTargetName, clientId, traceId);
            
            MatchCategory matchCategory = MatchCategory.fromPercentage(externalResponse.getRawMatchPercentage());
            RecommendedAction recommendedAction = RecommendedAction.fromMatchCategory(matchCategory);
            
            NameMatchRecord record = new NameMatchRecord(
                    contextId,
                    hashName(cleanedSourceName),
                    hashName(cleanedTargetName),
                    clientId,
                    externalResponse.getRawMatchPercentage(),
                    matchCategory,
                    recommendedAction,
                    "SUCCESS",
                    externalResponse.getMatchRequestId(),
                    traceId
            );
            
            nameMatchRecordRepository.save(record);
            
            logger.info("Name match processed successfully - TraceId: {}, ContextId: {}, Category: {}, Action: {}, Percentage: {}", 
                       traceId, contextId, matchCategory.getDisplayName(), recommendedAction.getDisplayName(), 
                       externalResponse.getRawMatchPercentage());
            
            return new NameMatchResponse(
                    contextId,
                    maskedSourceName,
                    maskedTargetName,
                    clientId,
                    externalResponse.getRawMatchPercentage(),
                    matchCategory.getDisplayName(),
                    recommendedAction.getDisplayName(),
                    "SUCCESS",
                    "Name match evaluated successfully",
                    traceId
            );
            
        } catch (Exception e) {
            logger.error("Name match processing failed - TraceId: {}, ContextId: {}, Error: {}", 
                        traceId, contextId, e.getMessage(), e);
            
            NameMatchRecord failedRecord = new NameMatchRecord(
                    contextId,
                    hashName(cleanedSourceName),
                    hashName(cleanedTargetName),
                    clientId,
                    0,
                    MatchCategory.WEAK_MATCH,
                    RecommendedAction.REJECT,
                    "FAILED",
                    null,
                    traceId
            );
            
            nameMatchRecordRepository.save(failedRecord);
            
            throw e;
        }
    }
    
    private void validateRequest(NameMatchRequest request) {
        if (request.getSourceName() == null || request.getSourceName().trim().isEmpty()) {
            throw new ValidationException("Source name is required");
        }
        if (request.getTargetName() == null || request.getTargetName().trim().isEmpty()) {
            throw new ValidationException("Target name is required");
        }
    }
    
    private String cleanName(String name) {
        if (name == null) {
            return "";
        }
        return name.trim().replaceAll("\\s+", " ");
    }
    
    private String maskPII(String name) {
        if (name == null || name.length() <= 2) {
            return "***";
        }
        return name.charAt(0) + "*".repeat(Math.max(0, name.length() - 2)) + name.charAt(name.length() - 1);
    }
    
    private String hashName(String name) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] hash = md.digest(name.getBytes());
            StringBuilder hexString = new StringBuilder();
            for (byte b : hash) {
                String hex = Integer.toHexString(0xff & b);
                if (hex.length() == 1) {
                    hexString.append('0');
                }
                hexString.append(hex);
            }
            return hexString.toString();
        } catch (NoSuchAlgorithmException e) {
            throw new RuntimeException("SHA-256 algorithm not available", e);
        }
    }
}