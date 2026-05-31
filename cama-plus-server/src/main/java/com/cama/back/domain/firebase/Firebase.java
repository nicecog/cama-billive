package com.cama.back.domain.firebase;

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
public class Firebase {

    @ApiModelProperty(value = "파베 토큰")
    private String token;

    @ApiModelProperty(value = "디바이스 모델명")
    private String device;

    @ApiModelProperty(value = "플랫폼")
    private Platform platform;

    @Override
    public String toString() {
        return new ToStringBuilder(this, ToStringStyle.JSON_STYLE).toString();
    }

}
