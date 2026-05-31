package com.cama.back.dto.account;

import com.cama.back.domain.account.Gender;
import com.cama.back.domain.account.SignType;
import com.cama.back.domain.firebase.Firebase;
import io.swagger.annotations.ApiModelProperty;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;

@Getter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class AccountRequest {

    @ApiModelProperty(value = "로그인 이메일")
    private String email;

    @ApiModelProperty(value = "아임포트 impUid")
    private String impUid;

    @ApiModelProperty(value = "가입형태")
    private SignType signType;

    @ApiModelProperty(value = "패스워드")
    private String password;   // 패스워드

    @ApiModelProperty(value = "닉네임(SNS)")
    private String nickName;

    @ApiModelProperty(value = "Firebase 정보")
    private Firebase firebase;
    

    @ApiModelProperty(value = "로그인id")
    private String loginId;

    @ApiModelProperty(value = "이름")
    private String name;

    @ApiModelProperty(value = "전화번호")
    private String phone;

    @ApiModelProperty(value = "성별")
    private Gender gender;

    @ApiModelProperty(value = "생년월일")
    private String birthday;
    
    @ApiModelProperty(value = "언어")
    private String lang;

    @Override
    public String toString() {
        return new ToStringBuilder(this, ToStringStyle.JSON_STYLE).toString();
    }

}
