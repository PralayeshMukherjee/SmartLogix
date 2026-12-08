package com.example.smartlogix.service;



import com.example.smartlogix.client.OptimizationClient;
import com.example.smartlogix.dto.OptimizerHealthResponse;
import org.springframework.stereotype.Service;

@Service
public class RoutePlanningService {

    private final OptimizationClient optimizationClient;

    public RoutePlanningService(
            OptimizationClient optimizationClient) {
        this.optimizationClient = optimizationClient;
    }

    public OptimizerHealthResponse checkOptimizerHealth() {

        return optimizationClient.checkHealth();
    }
}