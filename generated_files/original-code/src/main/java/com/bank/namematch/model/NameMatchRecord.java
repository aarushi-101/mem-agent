package com.bank.namematch.model;

import jakarta.persistence.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "name_match_records")
public class NameMatchRecord {
    
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private String id;
    
    @Column(name = "context_id", nullable = false, unique = true)
    private String contextId;
    
    @Column(name = "source_name_hash", nullable = false)
    private String sourceNameHash;
    
    @Column(name = "target_name_hash", nullable = false)
    private String targetNameHash;
    
    @Column(name = "client_id")
    private String clientId;
    
    @Column(name = "raw_match_percentage", nullable = false)
    private int rawMatchPercentage;
    
    @Enumerated(EnumType.STRING)
    @Column(name = "match_category", nullable = false)
    private MatchCategory matchCategory;
    
    @Enumerated(EnumType.STRING)
    @Column(name = "recommended_action", nullable = false)
    private RecommendedAction recommendedAction;
    
    @Column(name = "status", nullable = false)
    private String status;
    
    @Column(name = "external_request_id")
    private String externalRequestId;
    
    @Column(name = "trace_id", nullable = false)
    private String traceId;
    
    @Column(name = "created_at", nullable = false)
    private LocalDateTime createdAt;
    
    @Column(name = "updated_at", nullable = false)
    private LocalDateTime updatedAt;
    
    public NameMatchRecord() {
        this.createdAt = LocalDateTime.now();
        this.updatedAt = LocalDateTime.now();
    }
    
    public NameMatchRecord(String contextId, String sourceNameHash, String targetNameHash,
                          String clientId, int rawMatchPercentage, MatchCategory matchCategory,
                          RecommendedAction recommendedAction, String status, String externalRequestId,
                          String traceId) {
        this();
        this.contextId = contextId;
        this.sourceNameHash = sourceNameHash;
        this.targetNameHash = targetNameHash;
        this.clientId = clientId;
        this.rawMatchPercentage = rawMatchPercentage;
        this.matchCategory = matchCategory;
        this.recommendedAction = recommendedAction;
        this.status = status;
        this.externalRequestId = externalRequestId;
        this.traceId = traceId;
    }
    
    @PreUpdate
    public void preUpdate() {
        this.updatedAt = LocalDateTime.now();
    }
    
    public String getId() {
        return id;
    }
    
    public void setId(String id) {
        this.id = id;
    }
    
    public String getContextId() {
        return contextId;
    }
    
    public void setContextId(String contextId) {
        this.contextId = contextId;
    }
    
    public String getSourceNameHash() {
        return sourceNameHash;
    }
    
    public void setSourceNameHash(String sourceNameHash) {
        this.sourceNameHash = sourceNameHash;
    }
    
    public String getTargetNameHash() {
        return targetNameHash;
    }
    
    public void setTargetNameHash(String targetNameHash) {
        this.targetNameHash = targetNameHash;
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
    
    public MatchCategory getMatchCategory() {
        return matchCategory;
    }
    
    public void setMatchCategory(MatchCategory matchCategory) {
        this.matchCategory = matchCategory;
    }
    
    public RecommendedAction getRecommendedAction() {
        return recommendedAction;
    }
    
    public void setRecommendedAction(RecommendedAction recommendedAction) {
        this.recommendedAction = recommendedAction;
    }
    
    public String getStatus() {
        return status;
    }
    
    public void setStatus(String status) {
        this.status = status;
    }
    
    public String getExternalRequestId() {
        return externalRequestId;
    }
    
    public void setExternalRequestId(String externalRequestId) {
        this.externalRequestId = externalRequestId;
    }
    
    public String getTraceId() {
        return traceId;
    }
    
    public void setTraceId(String traceId) {
        this.traceId = traceId;
    }
    
    public LocalDateTime getCreatedAt() {
        return createdAt;
    }
    
    public void setCreatedAt(LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }
    
    public LocalDateTime getUpdatedAt() {
        return updatedAt;
    }
    
    public void setUpdatedAt(LocalDateTime updatedAt) {
        this.updatedAt = updatedAt;
    }
}