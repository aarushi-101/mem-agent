package com.bank.namematch.model;

public enum MatchCategory {
    STRONG_MATCH("Strong Match"),
    MEDIUM_MATCH("Medium Match"),
    WEAK_MATCH("Weak Match");
    
    private final String displayName;
    
    MatchCategory(String displayName) {
        this.displayName = displayName;
    }
    
    public String getDisplayName() {
        return displayName;
    }
    
    public static MatchCategory fromPercentage(int percentage) {
        if (percentage >= 90) {
            return STRONG_MATCH;
        } else if (percentage >= 70) {
            return MEDIUM_MATCH;
        } else {
            return WEAK_MATCH;
        }
    }
}