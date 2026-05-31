# -*- coding: utf-8 -*-
"""Billive Gabia hosting comparison PPT for non-technical stakeholders."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

OUT = Path(__file__).resolve().parent / "Billive_Gabia_Hosting_Comparison.pptx"

NAVY = RGBColor(0x1A, 0x36, 0x5D)
TEAL = RGBColor(0x0D, 0x94, 0x88)
GRAY = RGBColor(0x55, 0x55, 0x55)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xF0, 0xF4, 0xF8)


def set_slide_bg(slide, rgb=LIGHT):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb


def add_title(slide, title, subtitle=None):
    set_slide_bg(slide)
    box = slide.shapes.add_textbox(Inches(0.6), Inches(0.5), Inches(12.2), Inches(1.2))
    tf = box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = NAVY
    if subtitle:
        box2 = slide.shapes.add_textbox(Inches(0.6), Inches(1.5), Inches(12.2), Inches(0.8))
        tf2 = box2.text_frame
        p2 = tf2.paragraphs[0]
        p2.text = subtitle
        p2.font.size = Pt(16)
        p2.font.color.rgb = GRAY


def add_bullets(slide, items, top=2.0, size=18):
    box = slide.shapes.add_textbox(Inches(0.7), Inches(top), Inches(12.0), Inches(5.0))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.size = Pt(size)
        p.font.color.rgb = GRAY
        p.space_after = Pt(10)
        p.level = 0


def add_table(slide, headers, rows, top=2.0, col_widths=None):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    left = Inches(0.5)
    width = Inches(12.3)
    height = Inches(min(0.45 * n_rows + 0.3, 4.8))
    table_shape = slide.shapes.add_table(n_rows, n_cols, left, Inches(top), width, height)
    table = table_shape.table

    if col_widths:
        for ci, w in enumerate(col_widths):
            table.columns[ci].width = Inches(w)

    for ci, h in enumerate(headers):
        cell = table.cell(0, ci)
        cell.text = h
        for p in cell.text_frame.paragraphs:
            p.font.bold = True
            p.font.size = Pt(11)
            p.font.color.rgb = WHITE
            p.alignment = PP_ALIGN.CENTER
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE

    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.cell(ri + 1, ci)
            cell.text = str(val)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(10)
                p.font.color.rgb = GRAY
                p.alignment = PP_ALIGN.CENTER if ci > 0 else PP_ALIGN.LEFT
            if ri % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xE8, 0xEE, 0xF4)


def add_pros_cons(slide, pros, cons, top=2.0):
    # Pros column
    box_p = slide.shapes.add_textbox(Inches(0.6), Inches(top), Inches(5.8), Inches(4.5))
    tf_p = box_p.text_frame
    h = tf_p.paragraphs[0]
    h.text = "장점"
    h.font.bold = True
    h.font.size = Pt(20)
    h.font.color.rgb = TEAL
    for item in pros:
        p = tf_p.add_paragraph()
        p.text = "• " + item
        p.font.size = Pt(14)
        p.font.color.rgb = GRAY
        p.space_after = Pt(6)

    box_c = slide.shapes.add_textbox(Inches(6.8), Inches(top), Inches(5.8), Inches(4.5))
    tf_c = box_c.text_frame
    h2 = tf_c.paragraphs[0]
    h2.text = "단점"
    h2.font.bold = True
    h2.font.size = Pt(20)
    h2.font.color.rgb = RGBColor(0xC0, 0x39, 0x2B)
    for item in cons:
        p = tf_c.add_paragraph()
        p.text = "• " + item
        p.font.size = Pt(14)
        p.font.color.rgb = GRAY
        p.space_after = Pt(6)


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # 1 Title
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, NAVY)
    t = slide.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.5), Inches(1.5))
    t.text_frame.paragraphs[0].text = "Billive(CAMA+) 가비아 호스팅"
    t.text_frame.paragraphs[0].font.size = Pt(40)
    t.text_frame.paragraphs[0].font.bold = True
    t.text_frame.paragraphs[0].font.color.rgb = WHITE
    s = slide.shapes.add_textbox(Inches(0.8), Inches(3.5), Inches(11.5), Inches(1.2))
    s.text_frame.paragraphs[0].text = "비용·구조 비교 및 개발/운영 분리 안내 (비IT 담당자용)"
    s.text_frame.paragraphs[0].font.size = Pt(20)
    s.text_frame.paragraphs[0].font.color.rgb = RGBColor(0xCC, 0xE5, 0xFF)
    d = slide.shapes.add_textbox(Inches(0.8), Inches(5.8), Inches(11.0), Inches(0.5))
    d.text_frame.paragraphs[0].text = "2026년 5월 가비아 공식 요금 기준 · CAMA 환자 앱 서버 이전"
    d.text_frame.paragraphs[0].font.size = Pt(14)
    d.text_frame.paragraphs[0].font.color.rgb = RGBColor(0xAA, 0xCC, 0xDD)

    # 2 목차
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "목차", "이 자료에서 설명하는 내용")
    add_bullets(
        slide,
        [
            "1. 우리가 올리는 서비스가 무엇인지 (쉬운 비유)",
            "2. 가비아 컨테이너 호스팅이란? 왜 2개가 필요한가?",
            "3. 운영만 올릴 때 월 비용 비교",
            "4. 개발 + 운영을 나눌 때 비용 비교",
            "5. 3년 약정 할인이 있을 때 (클라우드 VPS)",
            "6. 1년 총비용(TCO) — 서버·DB·알림까지",
            "7. 방식별 장단점 정리",
            "8. 추천 시나리오와 다음 단계",
        ],
        top=2.2,
        size=17,
    )

    # 3 서비스 구성
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "우리 서비스는 무엇을 올리나요?", "스마트폰 앱 뒤에서 돌아가는 '두 종류의 프로그램'")
    add_bullets(
        slide,
        [
            "환자용 앱(CAMA+) → 병원·케어·일정 등을 보여 주는 '창구' 역할 = API 서버 (cama-plus-server)",
            "정해진 시간에 푸시 알림·케어 만료 처리 = 배치 서버 (cama-back-batch) — 24시간 켜져 있어야 함",
            "환자·병원 데이터 저장소 = PostgreSQL 데이터베이스 (DB)",
            "푸시 알림 = Firebase(FCM) — 앱 알림은 Google 경유 (서버 종료 아님, 유지)",
            "비유: API = 매장 카운터 / 배치 = 새벽에 문 닫고 재고·알림 정리하는 직원 / DB = 창고",
        ],
        top=2.1,
        size=16,
    )

    # 4 컨테이너 호스팅 설명
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "가비아 '컨테이너 호스팅'이란?", "완성된 요리를 내놓는 '렌탈 주방'에 가깝습니다")
    add_bullets(
        slide,
        [
            "가비아가 Java(Spring Boot) 실행 환경·웹주소·DB·보안을 '세트'로 제공",
            "계약 1건 = 다른 고객과 완전히 분리된 공간 1개 (주로 웹 프로그램 1벌)",
            "그래서 API와 배치를 '완전히 나누려면' 최소 2계약이 기본 (앱=스탠더드, 배치=베이직)",
            "장점: 서버 설치·SSL·DB를 직접 안 해도 됨 → IT 인력 적어도 운영 가능",
            "단점: 세부 설정 자유도는 클라우드 VPS보다 낮음",
        ],
        top=2.1,
        size=16,
    )

    # 5 VPS 설명
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "가비아 '클라우드 VPS(가상 서버)'란?", "빈 사무실을 빌려 직접 책상·전기·보안을 꾸리는 방식")
    add_bullets(
        slide,
        [
            "인터넷에 연결된 '가상 컴퓨터' 1대를 빌림 — API·배치·DB를 한 대에 같이 설치 가능",
            "장점: 프로그램 배치·개발/운영 분리·확장을 우리가 자유롭게 설계",
            "단점: OS 업데이트, 백업, 보안, 장애 대응을 직접(또는 외주) 해야 함",
            "요금은 CPU·메모리·디스크를 고르는 방식 (컨테이너처럼 '스탠더드/베이직' 고정 메뉴가 아님)",
            "3년 약정 시 서버 이용료 최대 30% 할인 (가비아 클라우드 Gen2, 2026년 공지)",
        ],
        top=2.1,
        size=16,
    )

    # 6 운영만 월 비용
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "운영(실서비스)만 올릴 때 — 월 비용", "부가세 포함, 2026.5.21 이후 컨테이너 요금 / VPS는 VAT 포함 환산")
    add_table(
        slide,
        ["방식", "구성", "월 비용", "비고"],
        [
            ["컨테이너 호스팅", "앱 스탠더드 + 배치 베이직", "55,000원", "가비아 권장 분리 방식"],
            ["클라우드 VPS", "2CPU·4GB·1대", "약 89,000원", "API+배치+DB 한 대에 설치"],
            ["차이", "—", "VPS가 월 약 34,000원 더 비쌈", "약 62% 높은 편"],
        ],
        top=2.0,
        col_widths=[2.8, 3.5, 2.2, 3.5],
    )
    note = slide.shapes.add_textbox(Inches(0.6), Inches(5.2), Inches(12.0), Inches(1.5))
    note.text_frame.paragraphs[0].text = (
        "※ 컨테이너 최초 설치비: 계약당 11,000원 × 2 = 22,000원(1회). "
        "VPS는 공인 IP 등 소액이 추가될 수 있음."
    )
    note.text_frame.paragraphs[0].font.size = Pt(12)
    note.text_frame.paragraphs[0].font.color.rgb = GRAY

    # 7 Dev+Prod 월 비용
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "개발 + 운영을 모두 가비아에 둘 때 — 월 비용", "개발=테스트용, 운영=실제 환자용")
    add_table(
        slide,
        ["시나리오", "구성", "월 합계", "1년 총액(대략)"],
        [
            ["컨테이너 4계약", "Dev·Prod 각 Std+Basic", "110,000원", "약 136만원"],
            ["컨테이너 절약", "Dev Basic×2, Prod Std+Basic", "88,000원", "약 110만원"],
            ["VPS 1대 합침", "한 PC에 Dev+Prod 논리 분리", "약 89,000원", "약 107만원"],
            ["VPS 2대 분리", "Dev 2GB + Prod 4GB", "약 144,000원", "약 173만원"],
            ["혼합(실무)", "Dev=로컬 PC, Prod=컨테이너", "55,000원", "약 68만원"],
        ],
        top=2.0,
        col_widths=[2.5, 4.0, 2.3, 2.8],
    )

    # 8 VPS 1대 Dev+Prod 가능?
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "VPS 1대에 개발·운영을 같이 둘 수 있나요?", "가능하지만 '방 하나에 테스트 매장과 본매장'을 같이 두는 것과 비슷")
    add_bullets(
        slide,
        [
            "기술적으로 가능: 주소만 나눔(api-dev / api), DB 이름만 나눔(cama_dev / cama)",
            "배치(스케줄 알림)는 운영에만 켜 두면 개발 DB에 알림이 가지 않음",
            "장점: 월 1대 비용(약 8.9만)으로 Dev+Prod 동시 — 컨테이너 4계약(11만)보다 저렴",
            "단점: 설정 실수 시 테스트가 실서비스에 영향 / 한 대가 느려지면 둘 다 느림",
            "환자 서비스 안정이 중요하면 → 운영은 반드시 분리(컨테이너 2계약 또는 Prod 전용 VPS)",
        ],
        top=2.1,
        size=16,
    )

    # 9 3년 약정
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "클라우드 VPS — 3년 약정 할인 (참고)", "컨테이너 호스팅에는 동일 30% 약정이 공지되어 있지 않음")
    add_table(
        slide,
        ["약정", "서버 요금 할인", "이벤트(2026.8까지 신청 시)", "2v4g 월 환산 예시"],
        [
            ["없음", "0%", "—", "약 89,000원"],
            ["1년", "10%", "+2개월 무료", "약 80,000원"],
            ["2년", "20%", "+3개월 무료", "약 71,000원"],
            ["3년", "30%", "+4개월 무료", "약 62,000원"],
        ],
        top=2.0,
        col_widths=[1.8, 2.5, 3.5, 3.0],
    )
    note = slide.shapes.add_textbox(Inches(0.6), Inches(5.0), Inches(12.0), Inches(1.8))
    note.text_frame.word_wrap = True
    note.text_frame.paragraphs[0].text = (
        "※ 예시는 Prod VPS 2v4g(76,000+VAT+IP) 기준 단순 환산. "
        "실제는 gabiacloud.com 요금 계산기로 확정. "
        "컨테이너(55,000/월)는 3년 약정 30% 적용 시에도 VPS 약정가(62,000)와 비슷하거나 "
        "컨테이너가 여전히 유리한 경우가 많음(관리형 포함)."
    )
    note.text_frame.paragraphs[0].font.size = Pt(11)
    note.text_frame.paragraphs[0].font.color.rgb = GRAY

    # 10 TCO 1년
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "1년 총비용(TCO) 비교", "서버 + 대표 부가 항목 (트래픽·FCM은 사용량에 따라 변동)")
    add_table(
        slide,
        ["항목", "컨테이너 Prod", "VPS Prod 2v4g", "설명"],
        [
            ["서버(월×12)", "660,000", "약 1,068,000", "가장 큰 차이"],
            ["설치비(1회)", "22,000", "0", "컨테이너 2계약"],
            ["DB", "플랜 포함(5GB)", "같은 서버 설치", "VPS는 용량 직접 관리"],
            ["파일(이미지)", "웹 용량 5GB", "디스크 50GB+", "초과 시 추가 요금"],
            ["푸시(FCM)", "Firebase 별도", "동일", "Google 무료 한도 내 일반적"],
            ["1년 합계(서버만)", "약 68만", "약 107만", "인건비·운영 미포함"],
        ],
        top=1.95,
        col_widths=[2.2, 2.8, 2.8, 3.8],
    )

    # 11 TCO Dev+Prod
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "개발+운영 — 1년 TCO 요약", "인건비·외주 개발비는 포함하지 않음")
    add_table(
        slide,
        ["방식", "월", "1년(대략)", "IT 부담"],
        [
            ["Prod만 컨테이너", "55,000", "68만", "낮음"],
            ["Dev 로컬 + Prod 컨테이너", "55,000", "68만", "낮음·개발은 PC"],
            ["컨테이너 4계약", "110,000", "136만", "낮음·비용 최고"],
            ["VPS 1대 Dev+Prod", "89,000", "107만", "중간"],
            ["VPS 2대", "144,000", "173만", "중~높음·가장 안전"],
        ],
        top=2.0,
        col_widths=[3.2, 2.0, 2.2, 4.5],
    )

    # 12 장단점 컨테이너
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "장단점 — 컨테이너 (앱 스탠더드 + 배치 베이직)", "운영 환경 1벌 기준")
    add_pros_cons(
        slide,
        [
            "월 55,000원으로 VPS보다 저렴",
            "SSL·DB·Java 환경이 세트 — 설치 부담 적음",
            "API와 배치가 분리되어 한쪽 장애가 덜 전파",
            "가비아 매뉴얼·고객센터로 문의 가능",
            "Billive(Spring)에 맞는 상품",
        ],
        [
            "계약 2개·DB 2벌 관리 필요(설정 통일 필요)",
            "메모리·트래픽 초과 시 추가 요금",
            "Docker 여러 개 직접 띄우는 방식은 아님",
            "Dev까지 가비아에 두면 4계약·비용 급증",
        ],
    )

    # 13 장단점 VPS
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "장단점 — 클라우드 VPS 1대 (운영)", "2CPU·4GB 기준")
    add_pros_cons(
        slide,
        [
            "API·배치·DB를 한 곳에서 자유 설계",
            "Dev+Prod를 한 대에 나눠 비용 절감 가능",
            "3년 약정 시 할인·무료 기간",
            "나중에 사양만 키우기 쉬움",
            "트래픽 무료 구간 넉넉(최대 4TB 언급)",
        ],
        [
            "월 약 8.9만 — 컨테이너보다 약 3.4만 비쌈",
            "보안·백업·패치를 직접 또는 MSP 비용",
            "장애 시 원인 파악에 IT 역량 필요",
            "잘못 설정 시 서비스 전체 중단 위험",
        ],
    )

    # 14 장단점 Dev+Prod VPS 1
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "장단점 — VPS 1대에 개발+운영 동시", "비용은 낮지만 '실수 여지'가 큼")
    add_pros_cons(
        slide,
        [
            "월 약 8.9만 — 컨테이너 4계약(11만)보다 저렴",
            "테스트 주소와 실서비스 주소를 분리 가능",
            "개발용 DB와 운영 DB 분리 가능",
        ],
        [
            "테스트 실수가 실환자 데이터에 영향 가능",
            "한 대 리소스 공유 → 피크 시 둘 다 느림",
            "운영·개발 배포 절차를 문서로 엄격히 관리 필요",
            "의료·개인정보 서비스에는 분리 운영 권장",
        ],
    )

    # 15 추천
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "추천 시나리오 (요약)", "비용·안정·IT 역량의 균형")
    add_table(
        slide,
        ["우선순위", "선택", "이유"],
        [
            ["1순위 (운영)", "컨테이너 Std + Basic", "월 5.5만·관리형·Billive 구조와 일치"],
            ["개발", "지금처럼 PC + Docker DB", "추가 호스팅 0원·이미 검증됨"],
            ["Dev 서버 필요 시", "베이직×2 또는 VPS 2v2g", "월 3.3~5.5만"],
            ["장기·대규모", "Prod VPS 분리 + 약정", "할인·확장·MSP 검토"],
            ["비추", "운영을 VPS 1대 Dev+Prod만", "안정·컴플라이언스 리스크"],
        ],
        top=2.0,
        col_widths=[2.5, 3.5, 5.8],
    )

    # 16 다음 단계
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "다음 단계 (결정 체크리스트)", "경영·기획·IT 공통")
    add_bullets(
        slide,
        [
            "□ 운영: 가비아 컨테이너 앱(스탠더드) + 배치(베이직) 2계약 신청",
            "□ DB: 배치가 API와 같은 PostgreSQL을 쓰도록 연결 정보 통일",
            "□ 개발: 당분간 로컬 PC 유지 — 별도 Dev 호스팅은 필요 시만",
            "□ Firebase: 서비스 계정 JSON은 서버에 파일로 두지 않고 경로만 (보안)",
            "□ 도메인·SSL: api.cama.ai.kr 등 운영 URL 확정",
            "□ 견적 확정: 가비아 1544-4370 / gabiacloud 요금 계산기",
            "상세 기술 문서: F:\\cama_pjt\\docs\\BILLIVE_LOCAL_DEV_HANDOFF.md",
        ],
        top=2.0,
        size=16,
    )

    # 17 용어
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "용어 설명 (비IT)", "회의 시 참고")
    add_table(
        slide,
        ["용어", "쉬운 뜻"],
        [
            ["API 서버", "앱이 데이터를 요청하는 '카운터'"],
            ["배치", "사람 대신 정해진 시간에 도는 '자동 알림·정리'"],
            ["DB", "환자·병원 정보 창고"],
            ["컨테이너 호스팅", "요리까지 해 주는 렌탈 주방"],
            ["VPS", "빈 사무실 — 인테리어는 직접"],
            ["FCM", "스마트폰 알림 배달 (Google)"],
            ["Dev / Prod", "연습장 / 실제 매장"],
            ["TCO", "1년에 드는 총 비용"],
        ],
        top=2.0,
        col_widths=[3.0, 8.8],
    )

    # 18 마무리
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, TEAL)
    t = slide.shapes.add_textbox(Inches(1.0), Inches(2.8), Inches(11.0), Inches(1.5))
    t.text_frame.paragraphs[0].text = "감사합니다"
    t.text_frame.paragraphs[0].font.size = Pt(44)
    t.text_frame.paragraphs[0].font.bold = True
    t.text_frame.paragraphs[0].font.color.rgb = WHITE
    t.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    sub = slide.shapes.add_textbox(Inches(1.0), Inches(4.2), Inches(11.0), Inches(1.0))
    sub.text_frame.paragraphs[0].text = "문의: 가비아 1544-4370 · 기술: BILLIVE_LOCAL_DEV_HANDOFF.md"
    sub.text_frame.paragraphs[0].font.size = Pt(16)
    sub.text_frame.paragraphs[0].font.color.rgb = WHITE
    sub.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    prs.save(OUT)
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    build()
