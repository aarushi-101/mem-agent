package com.bank.namematch.model;

public enum RecommendedAction {
    APPROVE("Auto-approve"),
    MANUAL_REVIEW("Manual Review"),
    REJECT("Reject");
    
    private final String displayName;
    
    RecommendedAction(String displayName) {
        this.displayName = displayName;
    }
    
    public String getDisplayName() {
        return displayName;
    }
    
    public static RecommendedAction fromMatchCategory(MatchCategory category) {
        switch (category) {
            case STRONG_MATCH:
                return APPROVE;
            case MEDIUM_MATCH:
                return MANUAL_REVIEW;
            case WEAK_MATCH:
            default:
                return REJECT;
        }
    }
}