package com.bank.namematch.service;

import com.bank.namematch.dto.ExternalNameMatchRequest;
import com.bank.namematch.dto.ExternalNameMatchResponse;
import com.bank.namematch.exception.ExternalServiceException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.web.reactive.function.client.WebClientResponseException;
import reactor.core.publisher.Mono;
import reactor.util.retry.Retry;

import java.time.Duration;
import java.util.UUID;

@Service
public class ExternalNameMatchService {
    
    private static final Logger logger = LoggerFactory.getLogger(ExternalNameMatchService.class);
    
    private final WebClient webClient;
    private final String mockServiceBaseUrl;
    private final String mockServiceEndpoint;
    private final int timeoutMs;
    private final int maxRetryAttempts;
    private final long backoffDelayMs;
    
    public ExternalNameMatchService(WebClient.Builder webClientBuilder,
                                  @Value("${external.namematch.mock.base-url}") String mockServiceBaseUrl,
                                  @Value("${external.namematch.mock.endpoint}") String mockServiceEndpoint,
                                  @Value("${external.namematch.timeout}") int timeoutMs,
                                  @Value("${external.namematch.retry.max-attempts}") int maxRetryAttempts,
                                  @Value("${external.namematch.retry.backoff-delay}") long backoffDelayMs) {
        this.mockServiceBaseUrl = mockServiceBaseUrl;
        this.mockServiceEndpoint = mockServiceEndpoint;
        this.timeoutMs = timeoutMs;
        this.maxRetryAttempts = maxRetryAttempts;
        this.backoffDelayMs = backoffDelayMs;
        this.webClient = webClientBuilder
                .baseUrl(mockServiceBaseUrl)
                .build();
    }
    
    public ExternalNameMatchResponse callExternalNameMatchService(String sourceName, String targetName, 
                                                               String clientId, String traceId) {
        String maskedSourceName = maskPII(sourceName);
        String maskedTargetName = maskPII(targetName);
        
        logger.info("Calling external name match service - TraceId: {}, SourceName: {}, TargetName: {}, ClientId: {}", 
                   traceId, maskedSourceName, maskedTargetName, clientId);
        
        ExternalNameMatchRequest request = new ExternalNameMatchRequest(sourceName, targetName, clientId);
        
        try {
            ExternalNameMatchResponse response = webClient
                    .post()
                    .uri(mockServiceEndpoint)
                    .header("X-Trace-Id", traceId)
                    .bodyValue(request)
                    .retrieve()
                    .bodyToMono(ExternalNameMatchResponse.class)
                    .timeout(Duration.ofMillis(timeoutMs))
                    .retryWhen(Retry.backoff(maxRetryAttempts, Duration.ofMillis(backoffDelayMs))
                            .filter(throwable -> {
                                if (throwable instanceof WebClientResponseException) {
                                    WebClientResponseException ex = (WebClientResponseException) throwable;
                                    return ex.getStatusCode().is5xxServerError();
                                }
                                return true;
                            }))
                    .doOnError(throwable -> {
                        logger.error("External service call failed - TraceId: {}, Error: {}", 
                                   traceId, throwable.getMessage());
                    })
                    .block();
            
            if (response == null) {
                throw new ExternalServiceException("Received null response from external service");
            }
            
            logger.info("External service call successful - TraceId: {}, ResponseId: {}, RawMatchPercentage: {}", 
                       traceId, response.getMatchRequestId(), response.getRawMatchPercentage());
            
            return response;
            
        } catch (Exception e) {
            logger.error("External service call failed - TraceId: {}, Error: {}", traceId, e.getMessage(), e);
            throw new ExternalServiceException("Failed to call external name match service: " + e.getMessage(), e);
        }
    }
    
    private String maskPII(String name) {
        if (name == null || name.length() <= 2) {
            return "***";
        }
        return name.charAt(0) + "*".repeat(Math.max(0, name.length() - 2)) + name.charAt(name.length() - 1);
    }
}