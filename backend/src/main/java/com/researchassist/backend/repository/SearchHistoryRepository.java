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
 
    // 
    List<SearchHistory> findByUserId(Long userId);
   
    List<SearchHistory> findByUserIdOrderBySearchedAtDesc(Long userId);

    
}