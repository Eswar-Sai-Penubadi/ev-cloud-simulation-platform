package com.simplatform.api.storage;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.*;

@Component
public class S3ObjectStore implements ObjectStore {
    private final S3Client s3; private final String bucket;
    public S3ObjectStore(S3Client s3,@Value("${app.bucket}") String bucket){this.s3=s3;this.bucket=bucket;}
    public void put(String key,String body){s3.putObject(PutObjectRequest.builder().bucket(bucket).key(key).contentType("application/json").build(),RequestBody.fromString(body));}
    public String get(String key){return s3.getObjectAsBytes(GetObjectRequest.builder().bucket(bucket).key(key).build()).asUtf8String();}
}
