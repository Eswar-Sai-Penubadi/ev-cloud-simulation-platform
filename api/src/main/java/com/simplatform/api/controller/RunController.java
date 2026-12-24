package com.simplatform.api.controller;

import com.simplatform.api.model.*;
import com.simplatform.api.service.RunService;
import jakarta.validation.Valid;
import java.util.List;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;

@RestController @RequestMapping("/api/runs")
public class RunController {
    private final RunService service; public RunController(RunService service){this.service=service;}
    @PostMapping public ResponseEntity<Run> create(@Valid @RequestBody ScenarioRequest req)throws Exception{return ResponseEntity.status(HttpStatus.ACCEPTED).body(service.submit(req));}
    @GetMapping public List<Run> list(){return service.list();}
    @GetMapping("/{id}") public ResponseEntity<Run> get(@PathVariable String id){return service.get(id).map(ResponseEntity::ok).orElse(ResponseEntity.notFound().build());}
    @GetMapping(value="/{id}/result",produces=MediaType.APPLICATION_JSON_VALUE) public ResponseEntity<String> result(@PathVariable String id){String body=service.result(id);return body==null?ResponseEntity.notFound().build():ResponseEntity.ok(body);}
    @GetMapping("/{id}/kpis") public Object kpis(@PathVariable String id){return service.kpis(id);}
    @PostMapping("/{id}/summary") public Object summary(@PathVariable String id){return service.summary(id);}
}
