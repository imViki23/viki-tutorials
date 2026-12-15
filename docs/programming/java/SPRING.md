# Spring

## What is spring? 

Spring is a enterprise application framework. It provides a lot of helper classes, utilities, annotations, etc., which helps developers to build microservices, web applications etc.

## What is Spring Boot?

Spring Boot is a framework built on top of Spring. It adds features like embedded servers and auto-configuration, which help us in reducing a lot of boilerplate code.

## What is auto configuration? 

Spring Boot provides auto configuration via starters. There are many starters for different technologies, for Postgres, for Actuator, and that stuff. If we don't have these starters or auto configuration, you have to define the bean by yourself. Here, the Spring Boot team has defined the bean for us, and the properties of the bean can be customized using application.properties.

## What is IOC in Spring? 

Inversion of Control (IoC) is a design principle where the control of object creation and dependency management is inverted—transferred from your application code to an external container (in this case, the Spring IoC Container).

Instead of Car creating its own Engine, the Spring IoC Container creates the Engine and injects (passes) it into the Car at runtime. This is also known as Dependency Injection (DI).

## Spring Security implementation steps 

- Add `spring-boot-starter-security` library to `build.gradle`. 
- Create a config class and annotate it with the `@EnableMethodSecurity` annotation. In the config class, create a bean for `SecurityFilterChain`.
- In the `SecurityFilterChain` bean method, enter the URL which requires authentication and the URL which requires bypass.
- If the server is a resource server, then it has to do authorization by validating the JWT token passed to the server. To do that.
    - Create a custom filter by extending the `OncePerRequestFilter`.
    - Override `doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain filterChain)` in `OncePerRequestFilter` class to retrieve JWT token from request object and validate it, if the token is bad token then use response object and return `403`.
    - Register this filter as `http.addFilterBefore(appAuthorizationFilter, UsernamePasswordAuthenticationFilter.class)` in `SecurityFilterChain` bean method. 
    - Sometimes, the role from the JWT token can be used to populate the `Authentication` object, and that role from the authentication object will be used by `@PreAuthorize` annotation.
- If the server is an authentication server (or you can also call it an identity server), it is going to really validate the username and password. Here, there is no concept called filter. Instead, we need a concept called authentication provider.
    - There are different authentication providers.
    - In your case, if you are storing the username and password in your own PostgreSQL table, then you have to use the `DaoAuthenticationProvider` class.
    - The `DaoAuthenticationProvider` expects a `UserDetailsService` object. In our case, we have to create our own `UserDetailsService` by implementing it. The `UserDetailsService` interface contains a `loadUserByUsername` method, which we can override. Inside the `loadUserByUsername` method, we will use the `UserRepository` to fetch the details from the user table.
    - Register this provider as `http.authenticationProvider(authenticationProvider)` in `SecurityFilterChain` bean method.

### Implementation

## Authentication server

### Config class which validates username and password and generate JWT token

```java
import com.viki.api.auth.services.CustomUserDetailsService;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.dao.DaoAuthenticationProvider;
import org.springframework.security.config.annotation.authentication.configuration.AuthenticationConfiguration;
import org.springframework.security.config.annotation.method.configuration.EnableMethodSecurity;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;

@Configuration
@EnableMethodSecurity
@RequiredArgsConstructor
public class AuthSecurityConfig {

    private final CustomUserDetailsService userDetailsService;

    @Bean
    public DaoAuthenticationProvider authenticationProvider() {
        DaoAuthenticationProvider authProvider = new DaoAuthenticationProvider(userDetailsService);
        authProvider.setPasswordEncoder(passwordEncoder());
        return authProvider;
    }

    @Bean
    public AuthenticationManager authenticationManager(AuthenticationConfiguration authConfig) throws Exception {
        return authConfig.getAuthenticationManager();
    }

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }

    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http, DaoAuthenticationProvider authenticationProvider) {
        http.csrf(AbstractHttpConfigurer::disable)
                .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(auth -> auth
                        .anyRequest()
                        .permitAll()
                );
        http.authenticationProvider(authenticationProvider);
        return http.build();
    }
}

```

### UserDetailsService for fetching user table 

```java
import com.viki.api.auth.entities.UserEntity;
import com.viki.api.auth.repositories.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.stereotype.Service;

import java.util.Collections;

@Service
@RequiredArgsConstructor
public class CustomUserDetailsService implements UserDetailsService {

    private final UserRepository userRepository;

    @Override
    public UserDetails loadUserByUsername(String username) throws UsernameNotFoundException {
        UserEntity user = userRepository.findByEmailId(username)
                .orElseThrow(() -> new UsernameNotFoundException("User not found: " + username));
        SimpleGrantedAuthority authority = new SimpleGrantedAuthority(user.getRole().toString());
        return new User(
                user.getUserId().toString(),
                user.getPassword(),
                true,
                true, true, true,
                Collections.singletonList(authority)
        );
    }
}

```

## Resource server 

### Config class which validates JWT token

```java
package com.viki.api.catalog.configs;

import com.viki.api.security.filters.AppAuthorizationFilter;
import com.viki.api.security.services.OpaAuthorizationService;
import com.viki.api.security.utils.JwtUtils;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.method.configuration.EnableMethodSecurity;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;

@Configuration
@EnableMethodSecurity
public class CatalogSecurityConfig {

    @Bean
    public AppAuthorizationFilter appAuthorizationFilter(OpaAuthorizationService opaAuthorizationService, JwtUtils jwtUtils) {
        return new AppAuthorizationFilter(opaAuthorizationService, jwtUtils);
    }

    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http, AppAuthorizationFilter appAuthorizationFilter) {
        http.csrf(AbstractHttpConfigurer::disable)
                .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(auth -> auth
                        .requestMatchers("/v3/api-docs/**", "/swagger-ui/**", "/swagger-ui.html").permitAll()
                        .requestMatchers("/actuator/**").permitAll()
                        .anyRequest()
                        .authenticated()
                );
        http.addFilterBefore(appAuthorizationFilter, UsernamePasswordAuthenticationFilter.class);
        return http.build();
    }

}
```

### Filter which do actual JWT validation

```java
package com.viki.api.security.filters;

import com.viki.api.security.services.OpaAuthorizationService;
import com.viki.api.security.utils.JwtUtils;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.web.authentication.WebAuthenticationDetailsSource;
import org.springframework.util.StringUtils;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.Collections;
import java.util.List;

@RequiredArgsConstructor
public class AppAuthorizationFilter extends OncePerRequestFilter {

    private final OpaAuthorizationService opaAuthorizationService;
    private final JwtUtils jwtUtils;

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain filterChain) throws ServletException, IOException {

        // JWT
        String jwt = extractJwt(request);

        if (jwt != null) {
            if (!jwtUtils.validateJwtToken(jwt)) {
                response.sendError(HttpServletResponse.SC_UNAUTHORIZED, "Invalid or expired token");
                return;
            }

            String role = jwtUtils.getRoleFromJwtToken(jwt);
            String sub = jwtUtils.getSubjectFromJwtToken(jwt);
            String method = request.getMethod();
            String path = request.getRequestURI();
            List<GrantedAuthority> authorities = Collections.singletonList(new SimpleGrantedAuthority(role));

            // Set the authentication in the SecurityContext
            UsernamePasswordAuthenticationToken authentication = new UsernamePasswordAuthenticationToken(sub, null, authorities);
            authentication.setDetails(new WebAuthenticationDetailsSource().buildDetails(request));
            SecurityContextHolder.getContext().setAuthentication(authentication);

            boolean isAuthorized = opaAuthorizationService.isAuthorized(method, path, List.of(role));

            if (!isAuthorized) {
                response.sendError(HttpServletResponse.SC_FORBIDDEN, "Access Denied");
                return;
            }
        }

        filterChain.doFilter(request, response);
    }

    private String extractJwt(HttpServletRequest request) {
        String headerAuth = request.getHeader("Authorization");
        if (StringUtils.hasText(headerAuth) && headerAuth.startsWith("Bearer ")) {
            return headerAuth.substring(7);
        }
        return null;
    }
}

```
