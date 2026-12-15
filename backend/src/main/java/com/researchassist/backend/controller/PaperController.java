package com.researchassist.backend.controller;

import java.util.Map;
import org.springframework.web.client.RestTemplate;
import java.util.List;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;    
import com.researchassist.backend.model.Paper;
import com.researchassist.backend.repository.PaperRepository;
import java.security.Principal;
import java.util.ArrayList;
import org.springframework.beans.factory.annotation.Value;

@RestController
@RequestMapping("/api/papers")
public class PaperController {

    @Value("${fastapi.url}")
private String fastapiUrl;
// Then use:

    private RestTemplate restTemplate;

    private PaperRepository paperRepository;
  
    public PaperController(RestTemplate restTemplate, PaperRepository paperRepository) {
        this.restTemplate = restTemplate;
        this.paperRepository = paperRepository;
    }

   
    @GetMapping("/search")
    public List<?> searchPapers(@RequestParam String query, Principal principal) {
        String url = fastapiUrl + "/search?q=" + query;
        List<Map<String, String>> results = restTemplate.getForObject(url, List.class);

        
            List<Paper> savedPapers = new ArrayList<>();

        for (Map<String, String> result : results) {
        
            // Step 1: pull the values out of the map
    String title = result.get("title");
    String summary = result.get("summary");
    String published = result.get("published");
    String username = principal.getName();

    Paper paper = new Paper(null, title, summary, published, username);

    Paper saved = paperRepository.save(paper);

    savedPapers.add(saved);
        }


        //         - get title:     result.get("title")
        //         - get summary:   result.get("summary")
        //         - get published: result.get("published")
        //         - get username:  principal.getName()
        //         - create a new Paper using those 4 values (id will be null, MongoDB generates it)
        //         - save it:       paperRepository.save(paper)
        //         - add it to savedPapers

        return savedPapers;
    }
    
    @GetMapping("/ask")
    public Map<?,?> ask(@RequestParam String question) {
    String url = fastapiUrl + "/ask?question=" + question;
    return restTemplate.getForObject(url, Map.class);
    }

    @GetMapping("/summarize")
    public Map<?,?> summarize(@RequestParam String text) {
        String url = fastapiUrl + "/summarize?text=" + text;
        return restTemplate.getForObject(url, Map.class);
    }
}