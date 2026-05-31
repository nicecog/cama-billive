package com.cama.back.dto.account;

import io.swagger.annotations.ApiModelProperty;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class PatientFindLoginIdRequest {

    @ApiModelProperty(value = "이름", required = true)
    private String name;

    @ApiModelProperty(value = "전화번호", required = true)
    private String phone;
}
