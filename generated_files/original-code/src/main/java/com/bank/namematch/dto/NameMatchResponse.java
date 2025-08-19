package com.bank.namematch.dto;

import java.time.LocalDateTime;

public class NameMatchResponse {
    
    private String contextId;
    private String sourceName;
    private String targetName;
    private String clientId;
    private int rawMatchPercentage;
    private String matchCategory;
    private String recommendedAction;
    private String status;
    private String message;
    private String traceId;
    private LocalDateTime timestamp;
    
    public NameMatchResponse() {
        this.timestamp = LocalDateTime.now();
    }
    
    public NameMatchResponse(String contextId, String sourceName, String targetName, String clientId,
                           int rawMatchPercentage, String matchCategory, String recommendedAction,
                           String status, String message, String traceId) {
        this.contextId = contextId;
        this.sourceName = sourceName;
        this.targetName = targetName;
        this.clientId = clientId;
        this.rawMatchPercentage = rawMatchPercentage;
        this.matchCategory = matchCategory;
        this.recommendedAction = recommendedAction;
        this.status = status;
        this.message = message;
        this.traceId = traceId;
        this.timestamp = LocalDateTime.now();
    }
    
    public String getContextId() {
        return contextId;
    }
    
    public void setContextId(String contextId) {
        this.contextId = contextId;
    }
    
    public String getSourceName() {
        return sourceName;
    }
    
    public void setSourceName(String sourceName) {
        this.sourceName = sourceName;
    }
    
    public String getTargetName() {
        return targetName;
    }
    
    public void setTargetName(String targetName) {
        this.targetName = targetName;
    }
    
    public String getClientId() {
        return clientId;
    }
    
    public void setClientId(String clientId) {
        this.clientId = clientId;
    }
    
    public int getRawMatchPercentage() {
        return rawMatchPercentage;
    }
    
    public void setRawMatchPercentage(int rawMatchPercentage) {
        this.rawMatchPercentage = rawMatchPercentage;
    }
    
    public String getMatchCategory() {
        return matchCategory;
    }
    
    public void setMatchCategory(String matchCategory) {
        this.matchCategory = matchCategory;
    }
    
    public String getRecommendedAction() {
        return recommendedAction;
    }
    
    public void setRecommendedAction(String recommendedAction) {
        this.recommendedAction = recommendedAction;
    }
    
    public String getStatus() {
        return status;
    }
    
    public void setStatus(String status) {
        this.status = status;
    }
    
    public String getMessage() {
        return message;
    }
    
    public void setMessage(String message) {
        this.message = message;
    }
    
    public String getTraceId() {
        return traceId;
    }
    
    public void setTraceId(String traceId) {
        this.traceId = traceId;
    }
    
    public LocalDateTime getTimestamp() {
        return timestamp;
    }
    
    public void setTimestamp(LocalDateTime timestamp) {
        this.timestamp = timestamp;
    }
}