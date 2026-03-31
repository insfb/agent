package com.agent.service;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;

import java.util.Map;

@FeignClient(name = "python-agent", url = "${python.agent.url}")
public interface PythonAgentClient {

    @PostMapping(value = "/agent/execute", consumes = "application/json;charset=UTF-8")
    Map<String, Object> executeTask(@RequestBody Map<String, Object> request);

    @PostMapping(value = "/rag/query", consumes = "application/json;charset=UTF-8")
    Map<String, Object> ragQuery(@RequestBody Map<String, Object> request);

    @PostMapping(value = "/skills/call", consumes = "application/json;charset=UTF-8")
    Map<String, Object> callSkill(@RequestBody Map<String, Object> request);

    @PostMapping(value = "/mcp/coordinate", consumes = "application/json;charset=UTF-8")
    Map<String, Object> coordinateMcp(@RequestBody Map<String, Object> request);

    @PostMapping(value = "/weather/query", consumes = "application/json;charset=UTF-8")
    Map<String, Object> queryWeather(@RequestBody Map<String, Object> request);

    @PostMapping(value = "/chat", consumes = "application/json;charset=UTF-8")
    Map<String, Object> chat(@RequestBody Map<String, Object> request);

    @PostMapping(value = "/code/review", consumes = "application/json;charset=UTF-8")
    Map<String, Object> codeReview(@RequestBody Map<String, Object> request);
}    
