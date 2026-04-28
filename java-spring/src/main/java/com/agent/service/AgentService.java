package com.agent.service;

import com.agent.grpc.GeminiAgentServiceGrpc;
import com.agent.grpc.Agent;
import com.agent.model.dto.AgentRequest;
import com.agent.model.dto.AgentResponse;
import io.grpc.ManagedChannel;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.util.Map;
import java.util.UUID;

@Slf4j
@Service
@RequiredArgsConstructor
public class AgentService {
    
    private final ManagedChannel grpcChannel;
    
    public AgentResponse chat(AgentRequest request) {
        try {
            var stub = GeminiAgentServiceGrpc.newBlockingStub(grpcChannel);
            
            var req = Agent.ConversationRequest.newBuilder()
                    .setConversationId(request.getConversationId() != null ? 
                        request.getConversationId() : UUID.randomUUID().toString())
                    .setMessage(request.getPrompt())
                    .setSessionId(request.getSessionId() != null ? 
                        request.getSessionId() : "default")
                    .build();
            
            var response = stub.chat(req);
            
            return AgentResponse.builder()
                    .result(response.getResponse())
                    .success(response.getSuccess())
                    .error(response.getError())
                    .build();
        } catch (Exception e) {
            log.error("Error en chat gRPC: {}", e.getMessage());
            return AgentResponse.builder()
                    .success(false)
                    .error(e.getMessage())
                    .build();
        }
    }
    
    public AgentResponse processText(String prompt) {
        try {
            var stub = GeminiAgentServiceGrpc.newBlockingStub(grpcChannel);
            
            var req = Agent.TextRequest.newBuilder()
                    .setPrompt(prompt)
                    .build();
            
            var response = stub.processText(req);
            
            return AgentResponse.builder()
                    .result(response.getResult())
                    .success(response.getSuccess())
                    .error(response.getError())
                    .build();
        } catch (Exception e) {
            log.error("Error en processText gRPC: {}", e.getMessage());
            return AgentResponse.builder()
                    .success(false)
                    .error(e.getMessage())
                    .build();
        }
    }
    
    public AgentResponse processImage(String imagePath, String prompt) {
        try {
            var stub = GeminiAgentServiceGrpc.newBlockingStub(grpcChannel);
            
            var req = Agent.ImageRequest.newBuilder()
                    .setImagePath(imagePath)
                    .setPrompt(prompt)
                    .build();
            
            var response = stub.processImage(req);
            
            return AgentResponse.builder()
                    .result(response.getResult())
                    .success(response.getSuccess())
                    .error(response.getError())
                    .build();
        } catch (Exception e) {
            log.error("Error en processImage gRPC: {}", e.getMessage());
            return AgentResponse.builder()
                    .success(false)
                    .error(e.getMessage())
                    .build();
        }
    }
    
    public AgentResponse executeTask(String task, Map<String, String> context) {
        try {
            var stub = GeminiAgentServiceGrpc.newBlockingStub(grpcChannel);
            
            var reqBuilder = Agent.TaskRequest.newBuilder()
                    .setTask(task);
            
            if (context != null) {
                reqBuilder.putAllContext(context);
            }
            
            var response = stub.executeTask(reqBuilder.build());
            
            return AgentResponse.builder()
                    .result(response.getResult())
                    .success(response.getSuccess())
                    .error(response.getError())
                    .build();
        } catch (Exception e) {
            log.error("Error en executeTask gRPC: {}", e.getMessage());
            return AgentResponse.builder()
                    .success(false)
                    .error(e.getMessage())
                    .build();
        }
    }
}