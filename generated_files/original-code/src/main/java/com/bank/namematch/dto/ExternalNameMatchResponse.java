package com.bank.namematch.dto;

public class ExternalNameMatchResponse {
    
    private String matchRequestId;
    private int rawMatchPercentage;
    private String matchCategory;
    private String recommendedAction;
    private String status;
    private String message;
    
    public ExternalNameMatchResponse() {
    }
    
    public ExternalNameMatchResponse(String matchRequestId, int rawMatchPercentage, String matchCategory,
                                   String recommendedAction, String status, String message) {
        this.matchRequestId = matchRequestId;
        this.rawMatchPercentage = rawMatchPercentage;
        this.matchCategory = matchCategory;
        this.recommendedAction = recommendedAction;
        this.status = status;
        this.message = message;
    }
    
    public String getMatchRequestId() {
        return matchRequestId;
    }
    
    public void setMatchRequestId(String matchRequestId) {
        this.matchRequestId = matchRequestId;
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
}