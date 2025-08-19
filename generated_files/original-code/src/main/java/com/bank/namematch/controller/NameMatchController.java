package com.bank.namematch.controller;

import com.bank.namematch.dto.NameMatchRequest;
import com.bank.namematch.dto.NameMatchResponse;
import com.bank.namematch.service.NameMatchService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.responses.ApiResponses;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/v1/name-match/original")
@Tag(name = "Name Match", description = "Name matching operations for Customer Due Diligence")
public class NameMatchController {
    
    private static final Logger logger = LoggerFactory.getLogger(NameMatchController.class);
    
    private final NameMatchService nameMatchService;
    
    public NameMatchController(NameMatchService nameMatchService) {
        this.nameMatchService = nameMatchService;
    }
    
    @Operation(
        summary = "Process name match request",
        description = "Compares source name with target name and returns match percentage with recommended action"
    )
    @ApiResponses(value = {
        @ApiResponse(responseCode = "200", description = "Name match processed successfully"),
        @ApiResponse(responseCode = "400", description = "Invalid request data"),
        @ApiResponse(responseCode = "500", description = "Internal server error")
    })
    @PostMapping("/check")
    public ResponseEntity<NameMatchResponse> processNameMatch(@Valid @RequestBody NameMatchRequest request) {
        logger.info("Received name match request for clientId: {}", request.getClientId());
        
        NameMatchResponse response = nameMatchService.processNameMatch(request);
        
        return ResponseEntity.ok()
                .header("X-Trace-Id", response.getTraceId())
                .body(response);
    }
}