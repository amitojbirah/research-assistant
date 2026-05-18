package com.researchassist.backend.model;

import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;
import lombok.NoArgsConstructor;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.Setter;

@Document(collection = "papers")
@NoArgsConstructor
@AllArgsConstructor
@Getter
@Setter
public class Paper {

    @Id
    private String id;

    private String title;
    private String summary;
    private String published;
    private String savedBy;
}