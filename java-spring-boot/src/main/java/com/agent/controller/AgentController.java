package com.agent.controller;

import com.agent.service.PythonAgentClient;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/agent")
public class AgentController {

    @Autowired
    private PythonAgentClient pythonAgentClient;

    @PostMapping("/execute")
    public Map<String, Object> executeTask(@RequestBody Map<String, Object> request) {
        return pythonAgentClient.executeTask(request);
    }

    @PostMapping("/rag/query")
    public Map<String, Object> ragQuery(@RequestBody Map<String, Object> request) {
        return pythonAgentClient.ragQuery(request);
    }

    @PostMapping("/skills/call")
    public Map<String, Object> callSkill(@RequestBody Map<String, Object> request) {
        return pythonAgentClient.callSkill(request);
    }

    @PostMapping("/mcp/coordinate")
    public Map<String, Object> coordinateMcp(@RequestBody Map<String, Object> request) {
        return pythonAgentClient.coordinateMcp(request);
    }

    @PostMapping("/weather/query")
    public Map<String, Object> queryWeather(@RequestBody Map<String, Object> request) {
        return pythonAgentClient.queryWeather(request);
    }

    @PostMapping("/chat")
    public Map<String, Object> chat(@RequestBody Map<String, Object> request) {
        return pythonAgentClient.chat(request);
    }

    @PostMapping("/code/review")
    public Map<String, Object> codeReview(@RequestBody Map<String, Object> request) {
        return pythonAgentClient.codeReview(request);
    }

    @PostMapping("/webhook/github")
    public Map<String, Object> handleGithubWebhook(@RequestBody Map<String, Object> payload) {
        // 处理GitHub Webhook事件
        System.out.println("收到GitHub Webhook事件");
        System.out.println("事件类型: " + payload.get("action"));
        
        // 提取PR信息
        Map<String, Object> pullRequest = (Map<String, Object>) payload.get("pull_request");
        if (pullRequest != null) {
            String prUrl = (String) pullRequest.get("html_url");
            String repository = (String) ((Map<String, Object>) pullRequest.get("base")).get("repo").toString();
            int prNumber = (int) pullRequest.get("number");
            
            System.out.println("PR URL: " + prUrl);
            System.out.println("PR Number: " + prNumber);
            
            // 调用Python Agent进行代码审查
            Map<String, Object> reviewRequest = new java.util.HashMap<>();
            reviewRequest.put("pr_url", prUrl);
            reviewRequest.put("repository", repository);
            reviewRequest.put("pr_number", prNumber);
            
            return pythonAgentClient.codeReview(reviewRequest);
        }
        
        return java.util.Collections.singletonMap("status", "success");
    }
}
