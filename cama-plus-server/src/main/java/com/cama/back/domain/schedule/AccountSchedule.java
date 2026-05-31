package com.cama.back.domain.schedule;

import com.fasterxml.jackson.annotation.JsonFormat;
import com.fasterxml.jackson.annotation.JsonIgnore;
import com.vladmihalcea.hibernate.type.json.JsonBinaryType;
import lombok.*;
import org.hibernate.annotations.Type;
import org.hibernate.annotations.TypeDef;

import javax.persistence.*;
import java.time.LocalDateTime;
import java.util.List;

@Getter
@Setter
@Entity
@Builder
@AllArgsConstructor
@NoArgsConstructor
@EqualsAndHashCode(of = "seq")
@TypeDef(name = "jsonb", typeClass = JsonBinaryType.class)
public class AccountSchedule {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long seq;

    private Long accountSeq;

    @Type(type = "jsonb")
    @Column(columnDefinition = "jsonb")
    private List<Long> diseaseSeq;

    @Enumerated(EnumType.STRING)
    private ScheduleType scheduleType;

    private String scheduleName;

    private String startDate;

    private String endDate;

    private String time;

    private String memo;

    @Type(type = "jsonb")
    @Column(columnDefinition = "jsonb")
    private List<Long> days;

    private boolean repeat;

    private boolean alarm;

    @JsonIgnore
    @Column(name = "is_enabled")
    private boolean enabled;

    @Column(updatable = false, insertable = false)
    @JsonFormat(shape = JsonFormat.Shape.STRING, pattern = "yyyy-MM-dd HH:mm:ss", timezone = "Asia/Seoul")
    private LocalDateTime createdAt;

    @Column(updatable = false, insertable = false)
    @JsonFormat(shape = JsonFormat.Shape.STRING, pattern = "yyyy-MM-dd HH:mm:ss", timezone = "Asia/Seoul")
    private LocalDateTime updatedAt;

}
