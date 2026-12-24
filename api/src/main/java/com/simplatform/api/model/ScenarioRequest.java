package com.simplatform.api.model;

import jakarta.validation.constraints.*;

public record ScenarioRequest(
    @NotBlank @Size(max=120) String name,
    @Min(60) @Max(7200) int duration_s,
    @Pattern(regexp="city|highway") String profile,
    @Min(500) @Max(5000) int mass_kg,
    @Min(0) @Max(1500) int payload_kg,
    @DecimalMin("-10") @DecimalMax("15") double slope_deg,
    @DecimalMin("-40") @DecimalMax("80") double ambient_c,
    @DecimalMin("10") @DecimalMax("120") double battery_kwh,
    @Pattern(regexp="none|cell_imbalance|poor_cooling|sensor_drift") String fault) {}
