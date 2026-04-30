package com.researchassist.backend.repository;

// TODO 1: Import the SearchHistory model class
// TODO 2: Import JpaRepository from Spring Data
// TODO 3: Import the @Repository annotation
import com.researchassist.backend.model.SearchHistory;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

// TODO 4: Add the @Repository annotation above the interface

@Repository
public interface SearchHistoryRepository extends JpaRepository<SearchHistory, Long> {
    
    // TODO 5: Think about what JpaRepository needs as generic parameters
    // Hint: <EntityType, IdType>
    // - What entity is this repository for?
    // - What's the data type of the SearchHistory id field? (probably Long)
    
    
    // TODO 6: Declare a method to find all search history records for a specific user
    // Hint: Spring Data JPA can auto-generate the query if you name the method correctly
    // The pattern is: findBy<FieldName>
    // What field do we want to search by? (look at SearchHistory entity - it has userId)
    // 
    List<SearchHistory> findByUserId(Long userId);
   
    // Method should:
    // - Return a List of SearchHistory objects
    // - Take a Long userId as parameter
    // - Be named in a way Spring can auto-generate the SQL
   
    
    
    // TODO 7 (BONUS): Can you think of another useful method?
    // Hint: What if we want the searches sorted by most recent first?
    // Look up: findBy...OrderBy...Desc naming convention
    // (Try this one if you're feeling confident!)
    List<SearchHistory> findByUserIdOrderBySearchedAtDesc(Long userId);

    
}