package com.bank.namematch.controller;

import com.bank.namematch.dto.HealthResponse;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/name-match/original")
@Tag(name = "Health Check", description = "Health check endpoints")
public class HealthController {
    
    @Value("${spring.application.name:name-match-original}")
    private String serviceName;
    
    @Value("${app.version:1.0.0}")
    private String version;
    
    @Operation(
        summary = "Health check endpoint",
        description = "Returns the health status of the service"
    )
    @ApiResponse(responseCode = "200", description = "Service is healthy")
    @GetMapping("/health")
    public ResponseEntity<HealthResponse> health() {
        HealthResponse response = new HealthResponse("UP", serviceName, version);
        return ResponseEntity.ok(response);
    }
    
    @Operation(
        summary = "Readiness check endpoint",
        description = "Returns readiness status for Kubernetes readiness probe"
    )
    @ApiResponse(responseCode = "200", description = "Service is ready")
    @GetMapping("/health/ready")
    public ResponseEntity<HealthResponse> ready() {
        HealthResponse response = new HealthResponse("READY", serviceName, version);
        return ResponseEntity.ok(response);
    }
    
    @Operation(
        summary = "Liveness check endpoint",
        description = "Returns liveness status for Kubernetes liveness probe"
    )
    @ApiResponse(responseCode = "200", description = "Service is alive")
    @GetMapping("/health/live")
    public ResponseEntity<HealthResponse> live() {
        HealthResponse response = new HealthResponse("ALIVE", serviceName, version);
        return ResponseEntity.ok(response);
    }
}