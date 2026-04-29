package com.researchassist.backend.controller;

import com.researchassist.backend.model.Users;
import com.researchassist.backend.repository.UserRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;  // ← Add this import
import org.springframework.security.core.context.SecurityContextHolder; 
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/users")

public class UserController {
    @Autowired
    private UserRepository userRepository;

    @GetMapping
    public List<Users> getAllUsers() {
        return userRepository.findAll();
    }

    @PostMapping ("/test")
    public Users createUser(@RequestBody Users user) {
        return userRepository.save(user);
    }


    @GetMapping("/me")
public ResponseEntity<Users> getCurrentUser() {
    // TODO: Get email from SecurityContext
    // Hint: SecurityContextHolder.getContext().getAuthentication().getName()
    String email = SecurityContextHolder.getContext().getAuthentication().getName();
    
    // TODO: Find user by email
    // Hint: userRepository.findByEmail(email)
    //       It returns Optional<Users>, use .orElseThrow()
    Users user = userRepository.findByEmail(email).orElseThrow(()-> new RuntimeException("User not found"));
    
    // TODO: Return the user
    // Hint: ResponseEntity.ok(user)
    return ResponseEntity.ok(user);
}


}