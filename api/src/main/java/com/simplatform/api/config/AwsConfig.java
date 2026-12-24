package com.simplatform.api.config;

import java.net.URI;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.S3Configuration;

@Configuration
public class AwsConfig {
    @Value("${app.aws-endpoint:}") String endpoint;
    @Value("${app.region}") String region;
    private <T> void configureEndpoint(T builder) {
        if (endpoint != null && !endpoint.isBlank()) {
            if (builder instanceof software.amazon.awssdk.services.s3.S3ClientBuilder s3) s3.endpointOverride(URI.create(endpoint)).credentialsProvider(StaticCredentialsProvider.create(AwsBasicCredentials.create("test", "test")));
            if (builder instanceof software.amazon.awssdk.services.dynamodb.DynamoDbClientBuilder db) db.endpointOverride(URI.create(endpoint)).credentialsProvider(StaticCredentialsProvider.create(AwsBasicCredentials.create("test", "test")));
        }
    }
    @Bean S3Client s3() {
        var builder = S3Client.builder().region(Region.of(region)).serviceConfiguration(S3Configuration.builder().pathStyleAccessEnabled(true).build());
        configureEndpoint(builder); return builder.build();
    }
    @Bean DynamoDbClient dynamo() {
        var builder = DynamoDbClient.builder().region(Region.of(region));
        configureEndpoint(builder); return builder.build();
    }
}
