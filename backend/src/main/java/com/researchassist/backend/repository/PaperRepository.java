package com.researchassist.backend.repository;

import org.springframework.data.mongodb.repository.MongoRepository;
import com.researchassist.backend.model.Paper;

public interface PaperRepository extends MongoRepository<Paper, String> {


    // No need to write any code here - MongoRepository gives us all the basic CRUD methods for free!
}
