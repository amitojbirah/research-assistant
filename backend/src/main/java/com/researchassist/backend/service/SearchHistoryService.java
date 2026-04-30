package com.researchassist.backend.service;

// TODO 1: Import SearchHistory model
// TODO 2: Import SearchHistoryRepository
// TODO 3: Import UserRepository (we need to look up the current user)
// TODO 4: Import Users model
// TODO 5: Import these exactly (security stuff, don't worry about memorizing):

import com.researchassist.backend.model.SearchHistory;
import com.researchassist.backend.repository.SearchHistoryRepository;
import com.researchassist.backend.repository.UserRepository;    
import com.researchassist.backend.model.Users;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.core.userdetails.UserDetails;
// TODO 6: Import @Service annotation
// TODO 7: Import List

import org.springframework.stereotype.Service;
import java.util.List;  



// TODO 8: Add @Service annotation
@Service
public class SearchHistoryService {

    // TODO 9: Declare two private fields:
    // - SearchHistoryRepository searchHistoryRepository
    // - UserRepository userRepository

    private SearchHistoryRepository searchHistoryRepository;
    private UserRepository userRepository;
   

    // TODO 10: Write a constructor that takes both repositories as parameters
    // and assigns them to the fields above
    // Hint: Look at how AuthService constructor was written
    public SearchHistoryService(SearchHistoryRepository  searchHistoryRepository, UserRepository userRepository) {
        this.searchHistoryRepository = searchHistoryRepository;
        this.userRepository = userRepository;
        
    }

    // This helper method is provided for you - it gets the current logged-in user's email
    // (Your JwtAuthenticationFilter set this up - it's already in SecurityContext!)
    private String getCurrentUserEmail() {
        Object principal = SecurityContextHolder.getContext().getAuthentication().getPrincipal();
        if (principal instanceof UserDetails) {
            return ((UserDetails) principal).getUsername();
        }
        return principal.toString();
    }

    // TODO 11: Write saveSearch(String query) method
    // Steps inside the method:
    // a) Call getCurrentUserEmail() and store result in a String
    // b) Use userRepository to find the user by email
    //    Hint: findByEmail() returns Optional<Users> - call .orElseThrow() on it
    // c) Create a new SearchHistory object
    // d) Set its userId (use the user's id from step b)
    // e) Set its query (the parameter passed in)
    // f) Save it using searchHistoryRepository
    public void saveSearch(String query) {
        String email = getCurrentUserEmail();
        Users user = userRepository.findByEmail(email).orElseThrow(() -> new RuntimeException("User not found"));
        SearchHistory searchHistory = new SearchHistory();
        searchHistory.setUserId(user.getId());
        searchHistory.setQuery(query);
        searchHistoryRepository.save(searchHistory);
    }

    // TODO 12: Write getSearchHistory() method
    // Steps:
    // a) Get current user email (same as TODO 11a)
    // b) Find the user (same as TODO 11b)  
    // c) Return findByUserIdOrderBySearchedAtDesc() from searchHistoryRepository
    public List<SearchHistory> getSearchHistory() {
        String email = getCurrentUserEmail();
        Users user = userRepository.findByEmail(email).orElseThrow(() -> new RuntimeException("User not found"));
        return searchHistoryRepository.findByUserIdOrderBySearchedAtDesc(user.getId());
    }
}