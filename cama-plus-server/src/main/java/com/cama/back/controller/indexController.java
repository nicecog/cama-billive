package com.cama.back.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import springfox.documentation.annotations.ApiIgnore;

@RestController
@ApiIgnore
public class indexController {

    // 리스트
    @GetMapping(path = "/")
    public String getIndex() {
        return "cama-back";
    }

}
