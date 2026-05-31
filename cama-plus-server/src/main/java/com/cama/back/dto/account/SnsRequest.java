package com.cama.back.dto.account;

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
public class SnsRequest {

    @ApiModelProperty(value = "SNS 토큰", required = true)
    private String token;

    @ApiModelProperty(value = "SNS 타입", required = true)
    private SignType signType;

    @ApiModelProperty(value = "애플 계정 이름", required = true)
    private String appleId;

    @ApiModelProperty(value = "파베 정보", required = true)
    private Firebase firebase;

    @Override
    public String toString() {
        return new ToStringBuilder(this, ToStringStyle.JSON_STYLE).toString();
    }

}
