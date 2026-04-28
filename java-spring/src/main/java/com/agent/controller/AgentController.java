package com.agent.controller;

import com.agent.model.dto.AgentRequest;
import com.agent.model.dto.AgentResponse;
import com.agent.service.AgentService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/agent")
@RequiredArgsConstructor
public class AgentController {
    
    private final AgentService agentService;
    
    @PostMapping("/chat")
    public ResponseEntity<AgentResponse> chat(@RequestBody AgentRequest request) {
        return ResponseEntity.ok(agentService.chat(request));
    }
    
    @PostMapping("/text")
    public ResponseEntity<AgentResponse> processText(@RequestBody AgentRequest request) {
        return ResponseEntity.ok(agentService.processText(request.getPrompt()));
    }
    
    @PostMapping("/image")
    public ResponseEntity<AgentResponse> processImage(@RequestBody AgentRequest request) {
        return ResponseEntity.ok(agentService.processImage(
            request.getImagePath(), 
            request.getPrompt()
        ));
    }
    
    @PostMapping("/task")
    public ResponseEntity<AgentResponse> executeTask(@RequestBody AgentRequest request) {
        return ResponseEntity.ok(agentService.executeTask(
            request.getTask(), 
            request.getContext()
        ));
    }
    
    @GetMapping("/health")
    public ResponseEntity<String> health() {
        return ResponseEntity.ok("OK");
    }
}