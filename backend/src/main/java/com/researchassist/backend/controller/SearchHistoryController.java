package com.researchassist.backend.controller;

import com.researchassist.backend.model.SearchHistory;
import com.researchassist.backend.service.SearchHistoryService;
import com.researchassist.backend.dto.SaveSearchRequest;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/search-history")
public class SearchHistoryController {

    private SearchHistoryService searchHistoryService;

    public SearchHistoryController(SearchHistoryService searchHistoryService) {
        this.searchHistoryService = searchHistoryService;
    }

    @PostMapping
    public void saveSearch(@RequestBody SaveSearchRequest request) {
        searchHistoryService.saveSearch(request.getQuery());
    }

    @GetMapping
    public List<SearchHistory> getSearchHistory() {
        return searchHistoryService.getSearchHistory();
    }
}