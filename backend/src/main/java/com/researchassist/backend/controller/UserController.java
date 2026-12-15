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

    String email = SecurityContextHolder.getContext().getAuthentication().getName();
    

    Users user = userRepository.findByEmail(email).orElseThrow(()-> new RuntimeException("User not found"));
    

    return ResponseEntity.ok(user);
}


}