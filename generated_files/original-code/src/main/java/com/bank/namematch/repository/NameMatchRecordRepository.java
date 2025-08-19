package com.bank.namematch.repository;

import com.bank.namematch.model.NameMatchRecord;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

@Repository
public interface NameMatchRecordRepository extends JpaRepository<NameMatchRecord, String> {
    
    Optional<NameMatchRecord> findByContextId(String contextId);
    
    List<NameMatchRecord> findByClientId(String clientId);
    
    List<NameMatchRecord> findByStatus(String status);
    
    @Query("SELECT n FROM NameMatchRecord n WHERE n.createdAt BETWEEN :startDate AND :endDate")
    List<NameMatchRecord> findByCreatedAtBetween(@Param("startDate") LocalDateTime startDate, 
                                               @Param("endDate") LocalDateTime endDate);
    
    @Query("SELECT n FROM NameMatchRecord n WHERE n.clientId = :clientId AND n.createdAt >= :since")
    List<NameMatchRecord> findRecentByClientId(@Param("clientId") String clientId, 
                                             @Param("since") LocalDateTime since);
    
    @Query("DELETE FROM NameMatchRecord n WHERE n.createdAt < :cutoffDate")
    void deleteOldRecords(@Param("cutoffDate") LocalDateTime cutoffDate);
}