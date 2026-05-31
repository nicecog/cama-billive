package com.cama.back.security;

import com.cama.back.domain.firebase.Firebase;
import io.swagger.annotations.ApiModelProperty;

public class AuthenticationPassRequest {

    @ApiModelProperty(value = "ImpUid", required = true)
    private String impUid;

    @ApiModelProperty(value = "파베 정보", required = true)
    private Firebase firebase;

    protected AuthenticationPassRequest() {
    }

    public AuthenticationPassRequest(String impUid, Firebase firebase) {
        this.impUid = impUid;
        this.firebase = firebase;
    }

    public String getImpUid() {
        return impUid;
    }

    public Firebase getFirebase() {
        return firebase;
    }
}
