package com.agent.model.dto;

import lombok.Data;
import java.util.Map;

@Data
public class AgentRequest {
    private String prompt;
    private String task;
    private String sessionId;
    private String conversationId;
    private String imagePath;
    private Map<String, String> context;
}