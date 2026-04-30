package com.researchassist.backend.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.CreationTimestamp;

import java.time.LocalDateTime;

@Entity
@Table(name = "search_history")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class SearchHistory {
    
    // TODO 1: Add ID field
    // Should be:
    //   - @Id
    //   - @GeneratedValue(strategy = GenerationType.IDENTITY)
    //   - private Long id;
    @Id
    @GeneratedValue( strategy = GenerationType.IDENTITY)
    private Long id;


    
    // TODO 2: Add userId field
    // Should be:
    //   - @Column(name = "user_id", nullable = false)
    //   - private Long userId;
    @Column(name = "user_id", nullable =false)
    private Long userId;

    
    // TODO 3: Add query field (what they searched)
    // Should be:
    //   - @Column(nullable = false)
    //   - private String query;
    @Column(nullable =false)
    private String query;

    
    // TODO 4: Add searchedAt timestamp
    // Should be:
    //   - @CreationTimestamp
    //   - @Column(name = "searched_at", updatable = false)
    //   - private LocalDateTime searchedAt;
    @CreationTimestamp
    @Column(name="searched_at",updatable=false)
    private LocalDateTime searchedAt;

}