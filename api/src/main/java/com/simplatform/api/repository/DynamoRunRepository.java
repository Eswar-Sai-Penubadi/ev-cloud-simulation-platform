package com.simplatform.api.repository;

import com.simplatform.api.model.*;
import java.util.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.*;

@Repository @Profile("aws")
public class DynamoRunRepository implements RunRepository {
    private final DynamoDbClient db; private final String table;
    public DynamoRunRepository(DynamoDbClient db, @Value("${app.table}") String table){this.db=db;this.table=table;}
    public void save(Run r){
        Map<String,AttributeValue> item=new HashMap<>(); item.put("runId",s(r.getRunId())); item.put("name",s(r.getName())); item.put("status",s(r.getStatus().name())); item.put("createdAt",n(r.getCreatedAt())); item.put("updatedAt",n(r.getUpdatedAt()));
        if(r.getResultKey()!=null)item.put("result_key",s(r.getResultKey())); if(r.getError()!=null)item.put("error",s(r.getError()));
        db.putItem(PutItemRequest.builder().tableName(table).item(item).build());
    }
    public Optional<Run> findById(String id){var out=db.getItem(GetItemRequest.builder().tableName(table).key(Map.of("runId",s(id))).build());return out.hasItem()?Optional.of(map(out.item())):Optional.empty();}
    public List<Run> findAll(){List<Run> out=new ArrayList<>();db.scanPaginator(ScanRequest.builder().tableName(table).build()).items().forEach(i->out.add(map(i)));out.sort(Comparator.comparingLong(Run::getCreatedAt).reversed());return out;}
    private Run map(Map<String,AttributeValue> i){Run r=new Run(i.get("runId").s(),i.get("name").s());r.setStatus(RunStatus.valueOf(i.get("status").s()));r.setCreatedAt(Long.parseLong(i.get("createdAt").n()));r.setUpdatedAt(Long.parseLong(i.get("updatedAt").n()));if(i.containsKey("result_key"))r.setResultKey(i.get("result_key").s());if(i.containsKey("error"))r.setError(i.get("error").s());return r;}
    private static AttributeValue s(String v){return AttributeValue.builder().s(v).build();} private static AttributeValue n(long v){return AttributeValue.builder().n(Long.toString(v)).build();}
}
