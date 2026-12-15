package com.researchassist.backend.config;

import com.researchassist.backend.util.JwtUtil;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.ArrayList;

@Component
public class JwtAuthenticationFilter extends OncePerRequestFilter {
    
    @Autowired
    private JwtUtil jwtUtil;
    
    @Override
    protected void doFilterInternal(
            HttpServletRequest request,
            HttpServletResponse response,
            FilterChain filterChain
    ) throws ServletException, IOException {
        
        String header = request.getHeader("Authorization");
        
        if (header==null ||  !header.startsWith("Bearer ")) {
            filterChain.doFilter(request, response);
            return;
        }
        
        String token = header.substring(7);
        
        String email = jwtUtil.extractEmail(token);
        System.out.println("=== JWT DEBUG ===");
        System.out.println("Token: " + token.substring(0, 20) + "...");
System.out.println("Email: " + email);
System.out.println("Valid: " + jwtUtil.validateToken(token, email));
System.out.println("=================");
 
        if (jwtUtil.validateToken(token,email)) {
            // Create authentication object
            UsernamePasswordAuthenticationToken authentication = 
                new UsernamePasswordAuthenticationToken(email, null, new ArrayList<>());
            
            // Set it in security context
            SecurityContextHolder.getContext().setAuthentication(authentication);
        }
        
        // Continue with the request
        filterChain.doFilter(request, response);
    }
}