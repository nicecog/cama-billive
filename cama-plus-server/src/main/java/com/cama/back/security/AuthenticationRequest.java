package com.cama.back.security;

import com.cama.back.domain.firebase.Firebase;
import io.swagger.annotations.ApiModelProperty;

public class AuthenticationRequest {

    @ApiModelProperty(value = "로그인 아이디", required = true)
    private String principal;

    @ApiModelProperty(value = "로그인 비밀번호", required = true)
    private String credentials;

    @ApiModelProperty(value = "파베 정보", required = true)
    private Firebase firebase;

    protected AuthenticationRequest() {
    }

    public AuthenticationRequest(String principal, String credentials, Firebase firebase) {
        this.principal = principal;
        this.credentials = credentials;
        this.firebase = firebase;
    }

    public String getPrincipal() {
        return principal;
    }

    public String getCredentials() {
        return credentials;
    }

    public Firebase getFirebase() {
        return firebase;
    }
}
