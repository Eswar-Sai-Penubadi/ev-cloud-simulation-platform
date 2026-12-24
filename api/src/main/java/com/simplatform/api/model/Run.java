package com.simplatform.api.model;

public class Run {
    private String runId, name, resultKey, error;
    private RunStatus status;
    private long createdAt, updatedAt;
    public Run() {}
    public Run(String id, String name) { this.runId=id; this.name=name; this.status=RunStatus.QUEUED; this.createdAt=System.currentTimeMillis()/1000; this.updatedAt=createdAt; }
    public String getRunId(){return runId;} public void setRunId(String v){runId=v;}
    public String getName(){return name;} public void setName(String v){name=v;}
    public RunStatus getStatus(){return status;} public void setStatus(RunStatus v){status=v;}
    public long getCreatedAt(){return createdAt;} public void setCreatedAt(long v){createdAt=v;}
    public long getUpdatedAt(){return updatedAt;} public void setUpdatedAt(long v){updatedAt=v;}
    public String getResultKey(){return resultKey;} public void setResultKey(String v){resultKey=v;}
    public String getError(){return error;} public void setError(String v){error=v;}
}
