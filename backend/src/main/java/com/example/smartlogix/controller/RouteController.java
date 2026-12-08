package com.example.smartlogix.controller;

import com.example.smartlogix.dto.OptimizerHealthResponse;
import com.example.smartlogix.service.RoutePlanningService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/routes")
public class RouteController {

    private final RoutePlanningService routePlanningService;

    public RouteController(
            RoutePlanningService routePlanningService) {
        this.routePlanningService = routePlanningService;
    }

    @GetMapping("/optimizer-health")
    public OptimizerHealthResponse checkOptimizerHealth() {

        return routePlanningService.checkOptimizerHealth();
    }
}