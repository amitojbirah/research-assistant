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

    // TODO 1: Declare a private PaperRepository field
    private PaperRepository paperRepository;
    // TODO 2: Update this constructor to also accept PaperRepository as a parameter
    //         and assign it to the field
    public PaperController(RestTemplate restTemplate, PaperRepository paperRepository) {
        this.restTemplate = restTemplate;
        this.paperRepository = paperRepository;
    }

    // TODO 3: Add Principal principal as a second parameter to this method
    //         (Spring injects this automatically — gives you the logged-in user)
    @GetMapping("/search")
    public List<?> searchPapers(@RequestParam String query, Principal principal) {
        String url = fastapiUrl + "/search?q=" + query;
        List<Map<String, String>> results = restTemplate.getForObject(url, List.class);

        // TODO 4: Create an empty List<Paper> called savedPapers
            List<Paper> savedPapers = new ArrayList<>();
        // TODO 5: Loop through results, for each Map<String, String> result:
        for (Map<String, String> result : results) {
        
            // Step 1: pull the values out of the map
    String title = result.get("title");
    String summary = result.get("summary");
    String published = result.get("published");
    String username = principal.getName();

    // Step 2: create a Paper object
    // Your @AllArgsConstructor takes (id, title, summary, published, savedBy)
    // Pass null for id — MongoDB generates it automatically
    Paper paper = new Paper(null, title, summary, published, username);

    // Step 3: save to MongoDB
    Paper saved = paperRepository.save(paper);

    // Step 4: add to your list
    savedPapers.add(saved);
        }


        //         - get title:     result.get("title")
        //         - get summary:   result.get("summary")
        //         - get published: result.get("published")
        //         - get username:  principal.getName()
        //         - create a new Paper using those 4 values (id will be null, MongoDB generates it)
        //         - save it:       paperRepository.save(paper)
        //         - add it to savedPapers

        // TODO 6: return savedPapers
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