package com.simplatform.api.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.simplatform.api.model.*;
import com.simplatform.api.repository.RunRepository;
import com.simplatform.api.storage.ObjectStore;
import java.util.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

@Service
public class RunService {
    private final RunRepository repo; private final ObjectStore store; private final StringRedisTemplate redis; private final ObjectMapper mapper; private final RestClient analysis;
    public RunService(RunRepository repo,ObjectStore store,StringRedisTemplate redis,ObjectMapper mapper,@Value("${app.analysis-url}") String analysisUrl){this.repo=repo;this.store=store;this.redis=redis;this.mapper=mapper;this.analysis=RestClient.builder().baseUrl(analysisUrl).build();}
    public Run submit(ScenarioRequest req) throws Exception {String id=UUID.randomUUID().toString();store.put("scenarios/"+id+".json",mapper.writeValueAsString(req));Run run=new Run(id,req.name());repo.save(run);redis.opsForList().rightPush("sim:queue",id);return run;}
    public Optional<Run> get(String id){return repo.findById(id);} public List<Run> list(){return repo.findAll();}
    public String result(String id){return repo.findById(id).filter(r->r.getResultKey()!=null).map(r->store.get(r.getResultKey())).orElse(null);}
    public Object kpis(String id){return analysis.get().uri("/kpis/{id}",id).retrieve().body(Object.class);}
    public Object summary(String id){return analysis.post().uri("/summary/{id}",id).retrieve().body(Object.class);}
}
