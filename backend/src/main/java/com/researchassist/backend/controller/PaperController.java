package com.researchassist.backend.controller;

// TODO 1: Import RestTemplate
// TODO 2: Import List
// TODO 3: Import RestController, RequestMapping, GetMapping, RequestParam
// TODO 4: Import Map (we'll use Map to receive FastAPI response)
import java.util.Map;
import org.springframework.web.client.RestTemplate;
import java.util.List;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;    


// TODO 5: Add @RestController annotation
// TODO 6: Add @RequestMapping("/api/papers")
@RestController
@RequestMapping("/api/papers")
public class PaperController {

    // TODO 7: Declare private RestTemplate field
    private RestTemplate restTemplate;

    // TODO 8: Write constructor that takes RestTemplate as parameter
    public PaperController(RestTemplate restTemplate) {
        this.restTemplate = restTemplate;
    }

    // TODO 9: Write GET endpoint at "/search"
    // - Takes a @RequestParam String query
    // - Calls FastAPI: "http://localhost:8000/search?q=" + query
    // - Returns List of papers
    // Hint: restTemplate.getForObject(url, List.class)
    @GetMapping("/search")
    public List<?> searchPapers(@RequestParam String query) {
        String url = "http://localhost:8000/search?q=" + query;
        return restTemplate.getForObject(url, List.class);
    }

    // TODO 10: Write GET endpoint at "/summarize"
    // - Takes a @RequestParam String text
    // - Calls FastAPI: "http://localhost:8000/summarize?text=" + text
    // - Returns Map (contains the summary field)
    // Hint: restTemplate.getForObject(url, Map.class)
    @GetMapping("/summarize")
    public Map<?,?> summarize(@RequestParam String text) {
        String url = "http://localhost:8000/summarize?text=" + text;
        return restTemplate.getForObject(url, Map.class);
    }
}