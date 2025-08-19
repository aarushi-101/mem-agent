package com.bank.namematch.dto;

public class ExternalNameMatchRequest {
    
    private String sourceName;
    private String targetName;
    private String clientId;
    
    public ExternalNameMatchRequest() {
    }
    
    public ExternalNameMatchRequest(String sourceName, String targetName, String clientId) {
        this.sourceName = sourceName;
        this.targetName = targetName;
        this.clientId = clientId;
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
}