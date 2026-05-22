package com.researchassist.backend.repository;

// TODO: import MongoRepository
// TODO: import your Paper model
import org.springframework.data.mongodb.repository.MongoRepository;
import com.researchassist.backend.model.Paper;

public interface PaperRepository extends MongoRepository<Paper, String> {


    // No need to write any code here - MongoRepository gives us all the basic CRUD methods for free!
}

// TODO: create an interface PaperRepository that extends MongoRepository
//       MongoRepository needs two type params: <EntityClass, IdType>
//       Paper's @Id is a String, so what goes in those brackets?