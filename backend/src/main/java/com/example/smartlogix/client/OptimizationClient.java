package com.example.smartlogix.client;

import com.example.smartlogix.dto.OptimizerHealthResponse;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

@Component
public class OptimizationClient {
    private final RestClient restClient;
    public OptimizationClient(RestClient restClient){
        this.restClient = restClient;
    }
    public OptimizerHealthResponse checkHealth(){
        return restClient.get().uri("/health").retrieve().body(OptimizerHealthResponse.class);
    }
}
