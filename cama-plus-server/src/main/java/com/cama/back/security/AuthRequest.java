package com.cama.back.security;

import io.swagger.annotations.ApiModelProperty;

public class AuthRequest {

    @ApiModelProperty(value = "로그인 아이디", required = true)
    private String principal;

    @ApiModelProperty(value = "로그인 비밀번호", required = true)
    private String credentials;

    protected AuthRequest() {
    }

    public AuthRequest(String principal, String credentials) {
        this.principal = principal;
        this.credentials = credentials;
    }

    public String getPrincipal() {
        return principal;
    }

    public String getCredentials() {
        return credentials;
    }

}
