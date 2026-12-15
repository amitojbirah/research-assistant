package com.researchassist.backend.service;


import com.researchassist.backend.model.SearchHistory;
import com.researchassist.backend.repository.SearchHistoryRepository;
import com.researchassist.backend.repository.UserRepository;    
import com.researchassist.backend.model.Users;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.core.userdetails.UserDetails;


import org.springframework.stereotype.Service;
import java.util.List;  


@Service
public class SearchHistoryService {


    private SearchHistoryRepository searchHistoryRepository;
    private UserRepository userRepository;
   

    public SearchHistoryService(SearchHistoryRepository  searchHistoryRepository, UserRepository userRepository) {
        this.searchHistoryRepository = searchHistoryRepository;
        this.userRepository = userRepository;
        
    }

    private String getCurrentUserEmail() {
        Object principal = SecurityContextHolder.getContext().getAuthentication().getPrincipal();
        if (principal instanceof UserDetails) {
            return ((UserDetails) principal).getUsername();
        }
        return principal.toString();
    }

    public void saveSearch(String query) {
        String email = getCurrentUserEmail();
        Users user = userRepository.findByEmail(email).orElseThrow(() -> new RuntimeException("User not found"));
        SearchHistory searchHistory = new SearchHistory();
        searchHistory.setUserId(user.getId());
        searchHistory.setQuery(query);
        searchHistoryRepository.save(searchHistory);
    }

    public List<SearchHistory> getSearchHistory() {
        String email = getCurrentUserEmail();
        Users user = userRepository.findByEmail(email).orElseThrow(() -> new RuntimeException("User not found"));
        return searchHistoryRepository.findByUserIdOrderBySearchedAtDesc(user.getId());
    }
}