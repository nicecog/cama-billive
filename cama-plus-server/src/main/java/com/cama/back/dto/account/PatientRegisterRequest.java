package com.cama.back.dto.account;

import com.cama.back.domain.account.Gender;
import com.cama.back.domain.firebase.Firebase;
import io.swagger.annotations.ApiModelProperty;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class PatientRegisterRequest {

    @ApiModelProperty(value = "로그인 ID", required = true)
    private String loginId;

    @ApiModelProperty(value = "비밀번호", required = true)
    private String password;

    @ApiModelProperty(value = "비밀번호 확인", required = true)
    private String passwordConfirm;

    @ApiModelProperty(value = "이메일 (선택)")
    private String email;

    @ApiModelProperty(value = "이름", required = true)
    private String name;

    @ApiModelProperty(value = "전화번호", required = true)
    private String phone;

    @ApiModelProperty(value = "성별")
    private Gender gender;

    @ApiModelProperty(value = "생년월일 (yyyy-MM-dd)")
    private String birthday;

    @ApiModelProperty(value = "환자번호 (선택)")
    private String patientManagementNumber;

    @ApiModelProperty(value = "Firebase 정보")
    private Firebase firebase;

    @ApiModelProperty(value = "언어")
    private String lang;
}
