package com.bank.namematch.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public class NameMatchRequest {
    
    @NotBlank(message = "Source name is required")
    @Size(max = 255, message = "Source name must not exceed 255 characters")
    private String sourceName;
    
    @NotBlank(message = "Target name is required")
    @Size(max = 255, message = "Target name must not exceed 255 characters")
    private String targetName;
    
    @Size(max = 100, message = "Client identifier must not exceed 100 characters")
    private String clientId;
    
    public NameMatchRequest() {
    }
    
    public NameMatchRequest(String sourceName, String targetName, String clientId) {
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