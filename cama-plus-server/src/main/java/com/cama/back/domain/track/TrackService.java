package com.cama.back.domain.track;

import com.cama.back.dto.track.Disease;
import com.fasterxml.jackson.annotation.JsonFormat;
import com.fasterxml.jackson.annotation.JsonIgnore;
import com.vladmihalcea.hibernate.type.json.JsonBinaryType;
import lombok.*;
import org.hibernate.annotations.Type;
import org.hibernate.annotations.TypeDef;
import org.hibernate.annotations.UpdateTimestamp;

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
public class TrackService {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long seq;

    private Long accountSeq;

    private Long hospitalSeq;

    //private String diseaseStage;

    private Long diseaseSeq;

    private Long days;

    //private String treatment;

    @Type(type = "jsonb")
    @Column(columnDefinition = "jsonb")
    private Disease disease;

    private String interest;

    @Enumerated(EnumType.STRING)
    private TrackStatus status;

    @Type(type = "jsonb")
    @Column(columnDefinition = "jsonb")
    private String data;

    @JsonIgnore
    @Column(name = "is_enabled")
    private boolean enabled;

    @Column(updatable = false, insertable = false)
    @JsonFormat(shape = JsonFormat.Shape.STRING, pattern = "yyyy-MM-dd HH:mm:ss", timezone = "Asia/Seoul")
    private LocalDateTime createdAt;

    @UpdateTimestamp
    @Column(updatable = true, insertable = false)
    @JsonFormat(shape = JsonFormat.Shape.STRING, pattern = "yyyy-MM-dd HH:mm:ss", timezone = "Asia/Seoul")
    private LocalDateTime updatedAt;

}
