package com.cama.back.config;

import com.cama.back.security.*;
import com.cama.back.service.account.AccountService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.access.AccessDecisionManager;
import org.springframework.security.access.AccessDecisionVoter;
import org.springframework.security.access.vote.UnanimousBased;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.config.annotation.authentication.builders.AuthenticationManagerBuilder;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.builders.WebSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.config.annotation.web.configuration.WebSecurityConfigurerAdapter;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.web.access.expression.WebExpressionVoter;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;
import org.springframework.web.cors.CorsUtils;

import java.util.ArrayList;
import java.util.List;

@Configuration
@EnableWebSecurity
public class SecurityConfig extends WebSecurityConfigurerAdapter {

    private final JwtAccessDeniedHandler accessDeniedHandler;

    private final EntryPointUnauthorizedHandler unauthorizedHandler;

    public SecurityConfig(JwtAccessDeniedHandler accessDeniedHandler, EntryPointUnauthorizedHandler unauthorizedHandler) {
        this.accessDeniedHandler = accessDeniedHandler;
        this.unauthorizedHandler = unauthorizedHandler;
    }

    @Autowired
    public void configureAuthentication(AuthenticationManagerBuilder builder, JwtAuthenticationProvider authenticationProvider) {
        builder.authenticationProvider(authenticationProvider);
    }

    @Bean
    public JwtAuthenticationProvider jwtAuthenticationProvider(JWT jwt, AccountService accountService) {
        return new JwtAuthenticationProvider(jwt, accountService);
    }

    @Bean
    @Override
    public AuthenticationManager authenticationManagerBean() throws Exception {
        return super.authenticationManagerBean();
    }

    @Bean
    public JwtAuthenticationTokenFilter jwtAuthenticationTokenFilter() {
        return new JwtAuthenticationTokenFilter();
    }

    @Bean
    public ConnectionBasedVoter connectionBasedVoter() {
        return new ConnectionBasedVoter();
    }

    @Bean
    public AccessDecisionManager accessDecisionManager() {
        List<AccessDecisionVoter<?>> decisionVoters = new ArrayList<>();
        decisionVoters.add(new WebExpressionVoter());
        decisionVoters.add(connectionBasedVoter());
        // 모든 voter가 승인해야 해야한다.
        return new UnanimousBased(decisionVoters);
    }

    @Override
    public void configure(WebSecurity web) throws Exception {
        web.ignoring().antMatchers("/v2/api-docs", "/swagger-resources/**", "/swagger-ui.html", "/webjars/**");
    }

    @Override
    protected void configure(HttpSecurity http) throws Exception {

        http.httpBasic()
                .disable()
                .csrf()
                .disable()
                .formLogin()
                .disable()
                .sessionManagement()
                .sessionCreationPolicy(SessionCreationPolicy.STATELESS).and()
                .exceptionHandling()
                .accessDeniedHandler(accessDeniedHandler)
                .authenticationEntryPoint(unauthorizedHandler)
                .and()
                .authorizeRequests()
                .accessDecisionManager(accessDecisionManager())
                .requestMatchers(CorsUtils::isPreFlightRequest).permitAll()
                .antMatchers("/").permitAll()
                .antMatchers("/api/enums").permitAll()
                .antMatchers("/api/auth").permitAll()
                .antMatchers("/api/auth/doctor").permitAll()
                .antMatchers("/api/auth/sns").permitAll()
                .antMatchers("/api/auth/pass").permitAll()
                .antMatchers("/api/auth/admin").permitAll()
                .antMatchers("/api/auth/secure").permitAll()
                .antMatchers("/api/common/**").permitAll()
                .antMatchers("/api/account/sns/check").permitAll()
                .antMatchers("/api/account/sign/check").permitAll()
                .antMatchers("/api/notice/**").permitAll()
                .antMatchers(HttpMethod.POST, "/api/account/iamport").permitAll()
                .antMatchers(HttpMethod.POST, "/api/account").permitAll()
                .antMatchers(HttpMethod.POST, "/api/account/find/id").permitAll()
                .antMatchers(HttpMethod.POST, "/api/account/find/id/check").permitAll()
                .antMatchers(HttpMethod.PUT, "/api/account/pwd").permitAll()
                .antMatchers(HttpMethod.POST, "/api/account/check").permitAll()
                .antMatchers(HttpMethod.POST, "/api/account/merge").permitAll()
                .antMatchers("/api/contents/**").permitAll()
                .antMatchers("/api/coaching/**").permitAll()
                .antMatchers("/api/track/service/guest/progress").permitAll()
                .antMatchers("/api/webview/account/**").permitAll()
                .antMatchers("/api/webview/contents/**").permitAll()
                .antMatchers("/api/webview/track/**").permitAll()
                .antMatchers("/api/webview/coaching/**").permitAll()
                .antMatchers("/api/webview/hospital/**").permitAll()
                .antMatchers("/api/webview/schedule/**").permitAll()
                .antMatchers("/api/webview/notification/**").permitAll()
                .antMatchers("/api/webview/common/**").permitAll()
                .antMatchers("/api/account/general/**").permitAll()
                .antMatchers("/api/account/patient/**").permitAll()
                .antMatchers(HttpMethod.GET, "/files/**").permitAll()

                .antMatchers("/api/team/**").hasAnyRole("USER")
                .antMatchers("/api/firebase/**").hasAnyRole("USER")
                .antMatchers("/api/design/**").hasAnyRole("USER")
                .antMatchers("/api/account/**").hasAnyRole("USER", "OWNER")
                .antMatchers("/api/doctor/**").hasAnyRole("DOCTOR")
                .antMatchers("/api/monitoring/**").hasAnyRole("DOCTOR")
                .antMatchers("/api/admin/**").hasAnyRole("ADMIN")
                .antMatchers("/api/**").hasAnyRole("USER")
                .anyRequest().authenticated();
        // jwt
        http
                .addFilterBefore(jwtAuthenticationTokenFilter(), UsernamePasswordAuthenticationFilter.class);
    }

}
