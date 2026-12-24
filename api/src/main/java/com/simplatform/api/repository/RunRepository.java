package com.simplatform.api.repository;

import com.simplatform.api.model.Run;
import java.util.List;
import java.util.Optional;

public interface RunRepository { void save(Run run); Optional<Run> findById(String id); List<Run> findAll(); }
