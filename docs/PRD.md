# 개인 가게용 테이블 주문 집계 및 매출 관리 POS 웹앱 PRD

문서 버전: v1.0  
작성일: 2026-06-08  
대상 플랫폼: Windows PC, 동일 네트워크 태블릿/스마트폰 브라우저  
기술 방향: Python FastAPI + React + SQLite + 단일 PC 패키징  

---

## 1. 제품 개요

### 1.1 제품명

**Simple Table POS**

### 1.2 제품 목적

개인 식당, 분식점, 카페, 술집 등 소규모 매장에서 사용할 수 있는 **PC 기반 로컬 POS 웹앱**을 개발한다.

본 제품은 기존 상용 POS처럼 복잡한 기능을 모두 제공하기보다는, 개인 가게에서 가장 자주 사용하는 다음 기능에 집중한다.

- 테이블별 주문 현황 확인
- 테이블별 주문 입력 및 수정
- 결제 처리
- 메뉴 추가/삭제/변경 및 가격 변경
- 테이블 추가 및 배치 관리
- 일별/주별/월별/기간별 매출 조회
- 매출 그리드 조회 및 엑셀 다운로드
- SQLite 기반 로컬 DB 저장
- 단일 PC 실행 및 동일 네트워크 태블릿 접속

특히 연령이 높은 사용자도 쉽게 사용할 수 있도록 **큰 글자, 큰 버튼, 명확한 색상, 단순한 화면 흐름**을 핵심 UI/UX 원칙으로 한다.

---

## 2. 개발 배경

개인 매장에서는 다음과 같은 운영상의 요구가 있다.

```text
1. 테이블별 주문 내역을 빠르게 확인하고 싶다.
2. 테이블 위치를 실제 매장 구조처럼 보고 싶다.
3. 주문 금액과 현재 매출을 즉시 확인하고 싶다.
4. 메뉴와 가격을 직접 수정하고 싶다.
5. 테이블 추가 및 변경이 쉬워야 한다.
6. 일별, 주별, 월별 매출을 쉽게 조회하고 싶다.
7. 조회한 매출 데이터를 엑셀로 저장하고 싶다.
8. 인터넷 없이 PC 한 대로 운영하고 싶다.
9. 태블릿으로도 주문 입력 또는 테이블 확인이 가능했으면 좋겠다.
10. 고령 사용자도 쉽게 사용할 수 있어야 한다.
```

따라서 본 시스템은 **로컬 PC 기반 웹앱 + SQLite DB + 동일 네트워크 태블릿 접속** 구조로 설계한다.

---

## 3. 목표 사용자

| 사용자 | 주요 역할 |
|---|---|
| 매장 사장님 | 메뉴 관리, 가격 변경, 테이블 관리, 매출 조회, 영업 마감 |
| 직원 | 테이블 주문 입력, 추가 주문, 주문 수정, 결제 처리 |
| 고령 사용자 | 큰 버튼과 단순한 흐름으로 주문/결제 처리 |
| 홀 담당자 | 실제 매장 배치도 기반으로 테이블 선택 |
| 카운터 담당자 | 전체 테이블 현황, 결제, 매출 확인 |

---

## 4. 제품 핵심 컨셉

### 4.1 핵심 문장

```text
“실제 매장 테이블 배치도를 기반으로 주문을 입력하고,
테이블별 주문 현황과 매출을 한눈에 확인하는
개인 가게용 로컬 POS 웹앱”
```

### 4.2 주요 특징

| 구분 | 내용 |
|---|---|
| 실행 방식 | Windows PC에서 단일 프로그램처럼 실행 |
| DB | SQLite 로컬 파일 저장 |
| Frontend | React 기반 웹 UI |
| Backend | Python FastAPI |
| 접속 방식 | PC 브라우저 + 동일 네트워크 태블릿 브라우저 |
| 핵심 화면 | 테이블 배치도, 테이블 현황판 |
| 관리자 기능 | 메뉴/가격/테이블/매출/백업 관리 |
| 매출 조회 | 일별, 주별, 월별, 최대 3개월 기간 조회 |
| 다운로드 | 엑셀 다운로드 지원 |
| UI 방향 | 고령 사용자 친화형 대형 버튼 UI |

---

## 5. 시스템 구성

## 5.1 전체 아키텍처

```text
[Windows 메인 PC]
 ├─ SimpleTablePOS.exe
 │
 ├─ Python FastAPI Backend
 │   ├─ REST API
 │   ├─ SQLite 연동
 │   ├─ Excel Export
 │   ├─ Backup 처리
 │   └─ React 정적 파일 제공
 │
 ├─ React Frontend
 │   ├─ 테이블 배치도
 │   ├─ 테이블 현황판
 │   ├─ 주문 입력
 │   ├─ 관리자 메뉴
 │   ├─ 매출 조회
 │   └─ 설정 화면
 │
 ├─ SQLite DB
 │   └─ data/pos.db
 │
 └─ Local Browser
     └─ http://localhost:8000


[동일 네트워크 태블릿/스마트폰]
 └─ http://PC_IP:8000 접속
```

---

## 5.2 단일 PC 패키징 방향

본 시스템은 Python 백엔드와 React 프론트를 하나의 실행 패키지로 묶는다.

### 배포 구조

```text
SimpleTablePOS/
 ├─ SimpleTablePOS.exe
 ├─ data/
 │   └─ pos.db
 ├─ backup/
 │   └─ pos_YYYYMMDD_HHMMSS.db
 ├─ logs/
 │   └─ app.log
 ├─ config/
 │   └─ settings.json
 └─ README.txt
```

### 실행 흐름

```text
1. 사용자가 SimpleTablePOS.exe 실행
2. FastAPI 서버가 로컬에서 실행됨
3. SQLite DB가 없으면 자동 생성
4. React 정적 페이지를 FastAPI가 제공
5. 기본 브라우저가 http://localhost:8000 으로 자동 실행
6. 태블릿은 http://PC_IP:8000 으로 접속
```

### 단일 EXE에 대한 운영상 권장사항

완전한 단일 EXE 하나만 배포하는 것도 가능하지만, 실제 운영에서는 다음 방식이 더 안전하다.

```text
EXE + data 폴더 + backup 폴더 + logs 폴더 + config 폴더
```

이유는 다음과 같다.

- SQLite DB를 외부 파일로 관리해야 백업과 복구가 쉽다.
- 로그 파일을 별도 저장해야 장애 원인 분석이 쉽다.
- 설정 파일을 분리해야 매장별 설정 변경이 쉽다.
- EXE 교체 시에도 기존 주문/매출 데이터가 유지된다.

---

## 6. 기술 스택

| 영역 | 기술 |
|---|---|
| Backend | Python FastAPI |
| Frontend | React |
| Database | SQLite |
| ORM | SQLAlchemy 또는 SQLModel |
| API 방식 | REST API |
| Excel Export | openpyxl 또는 xlsxwriter |
| Packaging | PyInstaller |
| 실행 OS | Windows 10/11 |
| UI | 반응형 웹 UI |
| 태블릿 접속 | 동일 네트워크 브라우저 접속 |
| 정적 파일 제공 | FastAPI StaticFiles |
| 로그 | Python logging |
| 설정 | JSON 또는 DB app_settings |

---

## 7. 주요 화면 구성

## 7.1 화면 목록

| 화면 ID | 화면명 | 설명 |
|---|---|---|
| POS-001 | 테이블 배치도 | 실제 매장 구조 기반 테이블 선택 화면 |
| POS-002 | 테이블 현황판 | 카드형 테이블 주문 현황 화면 |
| POS-003 | 주문 입력 | 테이블별 메뉴 추가 및 수량 조정 |
| POS-004 | 주문 상세 | 주문 수정, 삭제, 결제 이동 |
| POS-005 | 결제 처리 | 결제 수단 선택 및 결제 완료 |
| POS-006 | 관리자 로그인 | 관리자 메뉴 접근 인증 |
| POS-007 | 관리자 메인 | 관리자 기능 메뉴 |
| POS-008 | 메뉴 관리 | 메뉴 추가/삭제/변경/가격 변경 |
| POS-009 | 카테고리 관리 | 메뉴 카테고리 관리 |
| POS-010 | 테이블 관리 | 테이블 추가/수정/비활성화 |
| POS-011 | 테이블 배치 편집 | 드래그 기반 테이블 위치 설정 |
| POS-012 | 매출 조회 | 일별/주별/월별/기간별 매출 조회 |
| POS-013 | 매출 상세 그리드 | 페이지네이션 기반 매출 목록 |
| POS-014 | 엑셀 다운로드 | 매출 데이터 엑셀 다운로드 |
| POS-015 | 영업 마감 | 일일 마감 및 DB 백업 |
| POS-016 | 백업/복원 | DB 백업 파일 관리 |
| POS-017 | 환경 설정 | 매장명, 자동 갱신, 백업 경로 등 |

---

## 8. 메인 화면 정책

## 8.1 기본 메인 화면

기본 메인 화면은 **테이블 배치도**로 설정한다.

### 이유

- 실제 매장 위치 기반으로 테이블을 찾기 쉽다.
- 고령 사용자에게 직관적이다.
- 태블릿 주문 입력에 적합하다.
- 테이블 번호를 외우지 않아도 위치로 선택할 수 있다.

## 8.2 보조 화면

보조 화면으로 **카드형 테이블 현황판**을 제공한다.

### 용도

- 카운터 PC에서 전체 매출/주문 상태 확인
- 사장님이 전체 주문 흐름 파악
- 테이블별 주문 금액, 메뉴 요약, 경과 시간 비교

---

## 9. 테이블 배치도 기능

## 9.1 기능 개요

실제 매장 구조처럼 테이블을 화면에 배치하고, 각 테이블을 클릭하여 주문 입력 또는 결제 화면으로 이동한다.

### 예시

```text
┌─────────────────────────────────────────────┐
│ 테이블 배치도        오늘 매출 835,000원     │
├─────────────────────────────────────────────┤
│                                             │
│ 입구                                        │
│                                             │
│ ┌────────┐   ┌────────┐      ┌────────┐     │
│ │ 1번    │   │ 2번    │      │ 카운터 │     │
│ │ 주문중 │   │ 빈자리 │      └────────┘     │
│ │29,000원│   │ 0원    │                     │
│ └────────┘   └────────┘                     │
│                                             │
│ ┌────────┐   ┌────────┐   ┌────────┐        │
│ │ 3번    │   │ 4번    │   │ 5번    │        │
│ │ 주문중 │   │계산대기│   │ 빈자리 │        │
│ │45,000원│   │57,000원│   │0원     │        │
│ └────────┘   └────────┘   └────────┘        │
│                                             │
│ 주방                                        │
└─────────────────────────────────────────────┘
```

---

## 9.2 일반 사용자 배치도 화면 요구사항

| 기능 | 설명 |
|---|---|
| 테이블 클릭 | 해당 테이블 주문 입력/상세 화면으로 이동 |
| 상태 표시 | 빈 테이블, 주문중, 계산대기 등 |
| 금액 표시 | 현재 테이블 주문 금액 |
| 인원 표시 | 입력된 인원 수 |
| 경과 시간 표시 | 주문 시작 후 경과 시간 |
| 색상 표시 | 상태별 색상 적용 |
| 자동 갱신 | 10초 또는 30초마다 갱신 |
| 태블릿 대응 | 터치 조작 가능 |
| 확대/축소 | 2차 기능으로 검토 |

---

## 9.3 관리자 테이블 배치 편집 기능

관리자 메뉴에서 **테이블 배치 편집** 기능을 제공한다.

### 1차 MVP 포함 기능

| 기능 | 설명 |
|---|---|
| 테이블 위치 이동 | 드래그 앤 드롭으로 위치 변경 |
| 배치 저장 | 변경된 x, y 좌표 저장 |
| 배치 초기화 | 기본 자동 배열로 복원 |
| 그리드 스냅 | 일정 간격에 맞춰 정렬 |
| 테이블 표시/숨김 | 비활성 테이블 숨김 |

### 2차 확장 기능

| 기능 | 설명 |
|---|---|
| 테이블 크기 변경 | 카드 width/height 조정 |
| 테이블 모양 선택 | 사각형/원형 |
| 회전 | 테이블 회전 |
| 입구/주방/카운터 추가 | 배경 오브젝트 배치 |
| 벽/구역선 그리기 | 매장 구조 표현 |
| 배치 템플릿 저장 | 여러 레이아웃 저장 |
| 확대/축소 | 큰 매장 대응 |

---

## 9.4 테이블 상태 색상

| 상태 | 색상 | 설명 |
|---|---|---|
| 빈 테이블 | 회색 | 주문 없음 |
| 주문중 | 파란색 | 일반 주문 진행 |
| 5만원 이상 | 초록색 | 주문 금액이 큰 테이블 |
| 계산 대기 | 주황색 | 손님이 계산 요청한 상태 |
| 결제 완료 | 어두운 회색 | 결제 완료 후 정리 필요 |
| 취소 | 빨간색 | 주문 취소 |

---

## 10. 테이블 현황판 기능

## 10.1 기능 개요

기존 UI 시안처럼 대형 카드 형태로 테이블 현황을 표시한다.

### 표시 정보

| 항목 | 설명 |
|---|---|
| 테이블 번호 | 1번 테이블 등 |
| 주문 상태 | 빈 테이블, 주문중, 계산대기 |
| 주문 메뉴 요약 | 제육볶음 x2, 공기밥 x2 등 |
| 주문 금액 | 현재 테이블 주문 합계 |
| 인원 수 | 2명, 3명 등 |
| 주문 시작 시간 | 예: 장 11:05 |
| 경과 시간 | 예: 37분 경과 |
| 상태 색상 | 카드 테두리 또는 배경색 |

### 상단 요약 카드

| 항목 | 설명 |
|---|---|
| 사용 중 테이블 | 예: 7 / 8 |
| 현재 주문 합계 | 미결제 주문 합계 |
| 오늘 매출 | 결제 완료 매출 합계 |
| 현재 시간 | 실시간 시계 |
| 영업일자 | 오늘 날짜 |

---

## 11. 주문 입력 기능

## 11.1 기능 개요

테이블을 선택한 후 메뉴를 빠르게 추가하고 주문을 저장한다.

## 11.2 주문 흐름

```text
1. 테이블 배치도 또는 현황판에서 테이블 선택
2. 주문 입력 화면 진입
3. 메뉴 카테고리 선택
4. 메뉴 버튼 클릭
5. 동일 메뉴 클릭 시 수량 증가
6. 주문 목록과 합계 자동 갱신
7. 주문 저장
8. 테이블 상태가 주문중으로 변경
```

## 11.3 주문 화면 요구사항

| 기능 | 설명 |
|---|---|
| 메뉴 카테고리 | 식사, 고기, 주류, 음료 등 |
| 메뉴 버튼 | 큰 버튼 형태로 표시 |
| 수량 증가 | 같은 메뉴 클릭 시 자동 증가 |
| 수량 감소 | 선택 항목 - 버튼 |
| 메뉴 삭제 | 선택 항목 삭제 |
| 주문 메모 | 덜 맵게, 나중에 제공 등 |
| 인원 입력 | 1명, 2명, 3명 등 |
| 합계 표시 | 실시간 총액 계산 |
| 주문 저장 | DB 저장 |
| 결제 이동 | 결제 화면으로 이동 |

---

## 12. 결제 처리 기능

## 12.1 결제 흐름

```text
1. 테이블 선택
2. 주문 상세 확인
3. 결제하기 클릭
4. 결제 수단 선택
5. 결제 완료 확인
6. 주문 상태 PAID 처리
7. 매출에 반영
8. 테이블을 빈 테이블로 변경
```

## 12.2 결제 수단

| 코드 | 표시명 |
|---|---|
| CASH | 현금 |
| CARD | 카드 |
| TRANSFER | 계좌이체 |
| SERVICE | 서비스/무료 처리 |

## 12.3 결제 완료 처리

결제 완료 시 다음 처리를 수행한다.

```text
1. orders.status = PAID
2. payments 테이블에 결제 정보 저장
3. orders.paid_at 기록
4. 매출 집계 대상에 포함
5. 테이블 현황 갱신
6. 테이블을 빈 상태로 변경
```

---

## 13. 관리자 메뉴

## 13.1 관리자 접근

관리자 메뉴는 비밀번호 입력 후 접근한다.

```text
[관리자 메뉴 진입]
 → 비밀번호 입력
 → 인증 성공
 → 관리자 메인 화면 표시
```

## 13.2 관리자 메뉴 구성

```text
관리자 메뉴
├─ 메뉴 관리
├─ 카테고리 관리
├─ 테이블 관리
├─ 테이블 배치 편집
├─ 매출 조회
├─ 엑셀 다운로드
├─ 영업 마감
├─ 백업/복원
└─ 환경 설정
```

---

## 14. 메뉴 관리

## 14.1 기능

| 기능 | 설명 |
|---|---|
| 메뉴 추가 | 메뉴명, 가격, 카테고리 등록 |
| 메뉴 변경 | 메뉴명, 카테고리, 정렬 순서 변경 |
| 가격 변경 | 메뉴 가격 수정 |
| 메뉴 삭제 | 판매중지 또는 비활성화 처리 |
| 판매 여부 | 판매중/판매중지 설정 |
| 정렬 순서 | 자주 쓰는 메뉴 상단 배치 |

## 14.2 메뉴 삭제 정책

주문 이력이 있는 메뉴는 물리 삭제하지 않고 `is_active = 0`으로 비활성화한다.

### 이유

- 과거 주문 내역 보존
- 과거 매출 통계 정합성 유지
- 가격 변경 후에도 과거 주문 금액 유지

## 14.3 가격 변경 정책

메뉴 가격이 변경되어도 기존 주문의 금액은 변경하지 않는다.

이를 위해 `order_items`에 주문 당시 메뉴명과 단가를 별도 저장한다.

```text
menus.price = 현재 메뉴 가격
order_items.unit_price = 주문 당시 가격
order_items.menu_name = 주문 당시 메뉴명
```

---

## 15. 테이블 관리

## 15.1 기능

| 기능 | 설명 |
|---|---|
| 테이블 추가 | 신규 테이블 등록 |
| 테이블명 변경 | 1번 테이블, 창가1, 룸1 등 |
| 테이블 삭제 | 비활성화 처리 |
| 테이블 순서 변경 | 현황판 표시 순서 변경 |
| 기본 인원 설정 | 선택 사항 |
| 배치도 연동 | 추가된 테이블을 배치 편집에서 위치 지정 |

## 15.2 테이블 삭제 정책

주문 이력이 있는 테이블은 물리 삭제하지 않고 `is_active = 0` 처리한다.

---

## 16. 매출 조회

## 16.1 매출 기준

매출은 주문 생성 시점이 아니라 **결제 완료 시점**을 기준으로 집계한다.

```text
기준 일자 = payments.paid_at 또는 orders.paid_at
```

---

## 16.2 조회 유형

| 조회 유형 | 설명 |
|---|---|
| 일별 조회 | 특정 날짜 매출 조회 |
| 주별 조회 | 특정 주간 매출 조회 |
| 월별 조회 | 특정 월 매출 조회 |
| 기간 조회 | 시작일~종료일 기준 매출 조회 |
| 최대 기간 | 최대 3개월 이내 |

---

## 16.3 기간 조회 제한

기간 조회는 최대 3개월까지만 허용한다.

### 초과 시 메시지

```text
조회 기간은 최대 3개월까지만 선택할 수 있습니다.
기간을 다시 선택해주세요.
```

---

## 16.4 매출 조회 필터

| 필터 | 설명 |
|---|---|
| 시작일 | 조회 시작일 |
| 종료일 | 조회 종료일 |
| 조회 단위 | 일별/주별/월별/기간 |
| 결제 수단 | 전체/현금/카드/계좌이체 |
| 테이블 | 전체/특정 테이블 |
| 메뉴명 | 선택 사항 |
| 상태 | 결제완료/취소 포함 여부 |

---

## 16.5 매출 요약 정보

조회 결과 상단에 다음 정보를 표시한다.

| 항목 | 설명 |
|---|---|
| 총 매출 | 조회 기간 내 결제 완료 금액 |
| 주문 건수 | 결제 완료 주문 수 |
| 평균 주문 금액 | 총 매출 / 주문 건수 |
| 현금 매출 | 현금 결제 합계 |
| 카드 매출 | 카드 결제 합계 |
| 계좌이체 매출 | 계좌이체 합계 |
| 취소 금액 | 취소 처리된 주문 금액 |

---

## 17. 매출 상세 그리드

## 17.1 표시 컬럼

| 컬럼 | 설명 |
|---|---|
| 번호 | 순번 |
| 결제일시 | 결제 완료 시각 |
| 주문번호 | 주문 ID |
| 테이블명 | 1번 테이블 등 |
| 주문 메뉴 요약 | 김치찌개 x2, 소주 x1 등 |
| 주문 금액 | 할인 전 금액 |
| 할인 금액 | 할인 적용 금액 |
| 결제 금액 | 최종 결제 금액 |
| 결제 수단 | 현금/카드/계좌이체 |
| 인원 수 | 2명, 3명 등 |
| 상태 | 결제완료/취소 |
| 메모 | 주문 메모 |

---

## 17.2 페이지네이션

### 요구사항

| 항목 | 요구사항 |
|---|---|
| 기본 페이지 크기 | 25건 |
| 선택 가능 페이지 크기 | 25 / 50 / 100건 |
| 페이지 이동 | 처음/이전/다음/마지막 |
| 현재 페이지 표시 | 예: 1 / 13 |
| 전체 건수 표시 | 예: 총 326건 |
| 처리 방식 | 서버 사이드 페이지네이션 |

### API 예시

```http
GET /api/sales/orders?start_date=2026-06-01&end_date=2026-06-08&page=1&page_size=25
```

---

## 18. 엑셀 다운로드

## 18.1 기능 개요

현재 조회 조건에 해당하는 매출 데이터를 엑셀 파일로 다운로드한다.

## 18.2 파일명 규칙

```text
sales_YYYYMMDD_YYYYMMDD.xlsx
```

예:

```text
sales_20260601_20260608.xlsx
```

---

## 18.3 엑셀 시트 구성

### Sheet 1: 매출 요약

| 항목 | 값 |
|---|---|
| 조회 시작일 | 2026-06-01 |
| 조회 종료일 | 2026-06-08 |
| 총 매출 | 4,250,000 |
| 주문 건수 | 326 |
| 평균 주문 금액 | 13,037 |
| 카드 매출 | 3,210,000 |
| 현금 매출 | 790,000 |
| 계좌이체 매출 | 250,000 |

### Sheet 2: 매출 상세

| 결제일시 | 주문번호 | 테이블명 | 메뉴요약 | 결제금액 | 결제수단 | 인원수 | 상태 |
|---|---:|---|---|---:|---|---:|---|
| 2026-06-08 12:31 | 1001 | 1번 테이블 | 제육볶음 x2, 소주 x1 | 29,000 | 카드 | 3 | 결제완료 |

### Sheet 3: 메뉴별 판매량

| 메뉴명 | 판매수량 | 매출금액 |
|---|---:|---:|
| 제육볶음 | 42 | 504,000 |
| 소주 | 61 | 305,000 |

---

## 18.4 엑셀 다운로드 API

```http
GET /api/sales/export/excel?start_date=2026-06-01&end_date=2026-06-08
```

---

## 19. 영업 마감

## 19.1 기능 개요

하루 영업 종료 시 당일 매출을 확정하고 SQLite DB를 백업한다.

## 19.2 마감 흐름

```text
1. 관리자 메뉴에서 영업 마감 선택
2. 미결제 테이블 확인
3. 미결제 테이블이 있으면 경고 표시
4. 결제 완료된 주문 기준 당일 매출 계산
5. 마감 데이터 저장
6. SQLite DB 자동 백업
7. 마감 완료 메시지 표시
```

## 19.3 미결제 테이블 경고

```text
아직 결제되지 않은 테이블이 있습니다.

1번 테이블: 29,000원
4번 테이블: 57,000원
6번 테이블: 38,000원

결제 완료 후 마감을 진행해주세요.
```

---

## 20. 백업 및 복원

## 20.1 자동 백업 시점

| 시점 | 설명 |
|---|---|
| 프로그램 시작 시 | 이전 상태 보호 |
| 영업 마감 시 | 일일 백업 |
| 관리자 수동 백업 | 필요 시 즉시 백업 |
| 복원 직전 | 현재 DB 보호 |

## 20.2 백업 파일명

```text
pos_YYYYMMDD_HHMMSS.db
```

## 20.3 복원 정책

복원 전 현재 DB를 자동 백업한 후, 선택한 백업 DB로 교체한다.

---

## 21. DB 설계 초안

## 21.1 categories

```sql
CREATE TABLE categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    sort_order INTEGER DEFAULT 0,
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

---

## 21.2 menus

```sql
CREATE TABLE menus (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER,
    name TEXT NOT NULL,
    price INTEGER NOT NULL,
    is_active INTEGER DEFAULT 1,
    sort_order INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

---

## 21.3 store_tables

```sql
CREATE TABLE store_tables (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_name TEXT NOT NULL,
    capacity INTEGER DEFAULT 0,
    sort_order INTEGER DEFAULT 0,
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

---

## 21.4 table_layouts

```sql
CREATE TABLE table_layouts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_id INTEGER NOT NULL,
    x INTEGER NOT NULL DEFAULT 0,
    y INTEGER NOT NULL DEFAULT 0,
    width INTEGER NOT NULL DEFAULT 160,
    height INTEGER NOT NULL DEFAULT 110,
    shape TEXT NOT NULL DEFAULT 'RECT',
    rotation INTEGER DEFAULT 0,
    z_index INTEGER DEFAULT 0,
    is_visible INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

### shape 값

```text
RECT    사각형 테이블
ROUND   원형 테이블
```

---

## 21.5 layout_objects

```sql
CREATE TABLE layout_objects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    object_type TEXT NOT NULL,
    label TEXT,
    x INTEGER NOT NULL DEFAULT 0,
    y INTEGER NOT NULL DEFAULT 0,
    width INTEGER NOT NULL DEFAULT 160,
    height INTEGER NOT NULL DEFAULT 80,
    rotation INTEGER DEFAULT 0,
    z_index INTEGER DEFAULT 0,
    is_visible INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

### object_type 값

```text
ENTRANCE
KITCHEN
COUNTER
TOILET
WALL
TEXT
```

---

## 21.6 orders

```sql
CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'OPEN',
    guest_count INTEGER DEFAULT 0,
    total_amount INTEGER DEFAULT 0,
    discount_amount INTEGER DEFAULT 0,
    final_amount INTEGER DEFAULT 0,
    memo TEXT,
    opened_at TEXT DEFAULT CURRENT_TIMESTAMP,
    paid_at TEXT,
    canceled_at TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

### status 값

```text
OPEN       주문중
WAIT_PAY   계산 대기
PAID       결제 완료
CANCELED   취소
```

---

## 21.7 order_items

```sql
CREATE TABLE order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    menu_id INTEGER,
    menu_name TEXT NOT NULL,
    unit_price INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    amount INTEGER NOT NULL,
    memo TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

---

## 21.8 payments

```sql
CREATE TABLE payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    payment_method TEXT NOT NULL,
    payment_amount INTEGER NOT NULL,
    paid_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

---

## 21.9 daily_closing

```sql
CREATE TABLE daily_closing (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    closing_date TEXT NOT NULL,
    total_sales INTEGER DEFAULT 0,
    cash_sales INTEGER DEFAULT 0,
    card_sales INTEGER DEFAULT 0,
    transfer_sales INTEGER DEFAULT 0,
    order_count INTEGER DEFAULT 0,
    closed_at TEXT DEFAULT CURRENT_TIMESTAMP,
    memo TEXT
);
```

---

## 21.10 app_settings

```sql
CREATE TABLE app_settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    setting_key TEXT NOT NULL UNIQUE,
    setting_value TEXT,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

---

## 22. API 설계 초안

## 22.1 테이블 현황 조회

```http
GET /api/tables/status
```

## 22.2 테이블 배치 조회

```http
GET /api/layout/tables
```

## 22.3 테이블 배치 저장

```http
PUT /api/admin/layout/tables
```

## 22.4 배경 오브젝트 조회

```http
GET /api/layout/objects
```

## 22.5 배경 오브젝트 저장

```http
PUT /api/admin/layout/objects
```

## 22.6 메뉴 목록 조회

```http
GET /api/menus
```

## 22.7 메뉴 추가

```http
POST /api/admin/menus
```

## 22.8 메뉴 수정 및 가격 변경

```http
PUT /api/admin/menus/{menu_id}
```

## 22.9 메뉴 삭제 또는 비활성화

```http
DELETE /api/admin/menus/{menu_id}
```

## 22.10 테이블 추가

```http
POST /api/admin/tables
```

## 22.11 테이블 수정

```http
PUT /api/admin/tables/{table_id}
```

## 22.12 테이블 비활성화

```http
DELETE /api/admin/tables/{table_id}
```

## 22.13 주문 생성

```http
POST /api/orders
```

## 22.14 주문 수정

```http
PUT /api/orders/{order_id}
```

## 22.15 결제 완료

```http
POST /api/orders/{order_id}/pay
```

## 22.16 매출 요약 조회

```http
GET /api/sales/summary?start_date=2026-06-01&end_date=2026-06-08
```

## 22.17 매출 상세 조회

```http
GET /api/sales/orders?start_date=2026-06-01&end_date=2026-06-08&page=1&page_size=25
```

## 22.18 메뉴별 판매량 조회

```http
GET /api/sales/menu-summary?start_date=2026-06-01&end_date=2026-06-08
```

## 22.19 엑셀 다운로드

```http
GET /api/sales/export/excel?start_date=2026-06-01&end_date=2026-06-08
```

---

## 23. UI/UX 요구사항

## 23.1 공통 원칙

| 항목 | 요구사항 |
|---|---|
| 글자 크기 | 기본 18px 이상 |
| 금액 표시 | 30px 이상 대형 표시 |
| 버튼 크기 | 최소 높이 60px 이상 |
| 터치 대응 | 태블릿에서 손가락 조작 가능 |
| 색상 | 상태별 고정 색상 |
| 화면 흐름 | 3단계 이내 주요 작업 완료 |
| 삭제/취소 | 확인 팝업 필수 |
| 관리자 기능 | 일반 화면과 분리 |
| 자동 갱신 | 10초 또는 30초 |
| 숫자 표시 | 천 단위 콤마 |
| 한글 중심 | 영어/아이콘 단독 사용 지양 |

---

## 23.2 피해야 할 UI

```text
1. 작은 아이콘 버튼
2. 복잡한 드롭다운
3. 한 화면에 너무 많은 정보 표시
4. 정밀 마우스 조작이 필요한 기능
5. 영어 중심 메뉴
6. 숨겨진 설정
7. 취소/삭제 확인 없는 즉시 처리
```

---

## 24. React 구현 고려사항

## 24.1 테이블 배치도

초기 구현은 HTML/CSS absolute positioning 기반을 추천한다.

```jsx
<div className="layout-canvas">
  {tables.map(table => (
    <TableBox
      key={table.table_id}
      table={table}
      style={{
        left: table.x,
        top: table.y,
        width: table.width,
        height: table.height
      }}
    />
  ))}
</div>
```

## 24.2 배치 편집

초기 드래그 편집은 `react-rnd` 사용을 추천한다.

### 이유

```text
1. 드래그와 리사이즈를 쉽게 구현할 수 있다.
2. React와 잘 맞는다.
3. HTML 카드 형태로 테이블 정보를 표시하기 쉽다.
4. POS UI 개발 난이도를 낮출 수 있다.
```

---

## 25. 패키징 요구사항

## 25.1 개발 환경 실행

### Backend

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Frontend

```bash
npm run dev
```

## 25.2 배포 빌드

```text
1. React 빌드
   npm run build

2. React build 결과물을 FastAPI static 폴더에 복사

3. FastAPI에서 index.html과 정적 리소스 제공

4. PyInstaller로 Python 앱 EXE 생성

5. 배포 폴더 구성
   SimpleTablePOS.exe
   data/
   backup/
   logs/
   config/
```

---

## 26. 비기능 요구사항

| 항목 | 요구사항 |
|---|---|
| 성능 | 테이블 30개, 메뉴 300개, 주문 10만 건 수준까지 안정 동작 |
| 동시 접속 | PC 1대 + 태블릿 3대 수준 |
| 오프라인 | 인터넷 없이 사용 가능 |
| DB | SQLite 단일 파일 |
| 조회 제한 | 매출 기간 조회 최대 3개월 |
| 보안 | 관리자 메뉴 비밀번호 보호 |
| 접근 | 동일 네트워크 접속 중심 |
| 백업 | 영업 마감 시 자동 백업 |
| 복구 | 백업 DB 선택 복원 |
| 로그 | 오류 로그 저장 |
| 사용성 | 고령 사용자도 쉽게 조작 가능 |
| 데이터 정합성 | 가격 변경 후에도 과거 주문 금액 유지 |

---

## 27. MVP 범위

## 27.1 1차 MVP 포함 기능

```text
1. Python FastAPI 백엔드
2. React 프론트엔드
3. SQLite DB
4. 단일 PC 실행 패키징
5. 동일 네트워크 태블릿 접속
6. 테이블 배치도 화면
7. 테이블 현황판 화면
8. 테이블별 주문 입력
9. 주문 수정 및 삭제
10. 결제 완료 처리
11. 관리자 로그인
12. 메뉴 추가/삭제/변경
13. 가격 변경
14. 카테고리 관리
15. 테이블 추가/수정/비활성화
16. 테이블 배치 위치 저장
17. 관리자 테이블 배치 편집
18. 일별 매출 조회
19. 주별 매출 조회
20. 월별 매출 조회
21. 최대 3개월 기간 매출 조회
22. 매출 상세 그리드
23. 페이지네이션 25/50/100건
24. 엑셀 다운로드
25. 영업 마감
26. DB 자동 백업
```

---

## 27.2 1차 MVP 제외 기능

```text
1. 카드 단말기 직접 연동
2. 현금영수증 자동 발행
3. 세금계산서 발행
4. 배달앱 연동
5. 재고 관리
6. 직원 근태 관리
7. 회원/포인트 관리
8. 클라우드 동기화
9. 앱스토어 배포
10. 복합 결제
11. 테이블 합석
12. 주방 프린터 자동 출력
13. 메뉴 이미지 관리
14. 배치도 벽/구역선 그리기
15. 배치도 확대/축소
```

---

## 28. 2차 확장 기능

| 기능 | 설명 |
|---|---|
| 주방 주문서 출력 | 주문 저장 시 주방 프린터 출력 |
| 영수증 출력 | 결제 완료 시 영수증 출력 |
| 복합 결제 | 카드 + 현금 등 |
| 테이블 이동 | 1번 테이블 주문을 3번 테이블로 이동 |
| 테이블 합석 | 여러 테이블 주문 합치기 |
| 할인 기능 | 금액 할인, 비율 할인 |
| 메뉴 이미지 | 메뉴 버튼에 이미지 표시 |
| 매출 차트 | 일/월 매출 그래프 |
| 라이트/다크 테마 | 사용자 선택 |
| 주방 화면 | 조리 상태 관리 |
| 주문 알림음 | 주문 추가 시 알림 |
| 배치도 고급 편집 | 벽, 입구, 카운터, 주방, 화장실 표시 |
| 클라우드 백업 | 외부 저장소 백업 |

---

## 29. 개발 단계

## Phase 1: 기본 시스템 구축

```text
1. FastAPI 프로젝트 구성
2. React 프로젝트 구성
3. SQLite DB 스키마 구성
4. 메뉴/카테고리 API 구현
5. 테이블 API 구현
6. 주문 API 구현
7. 결제 API 구현
```

## Phase 2: POS 기본 화면 개발

```text
1. 테이블 배치도 화면 개발
2. 테이블 현황판 화면 개발
3. 주문 입력 화면 개발
4. 주문 상세 화면 개발
5. 결제 처리 화면 개발
6. 상태별 색상 적용
7. 자동 갱신 적용
```

## Phase 3: 관리자 기능 개발

```text
1. 관리자 로그인
2. 메뉴 추가/수정/비활성화
3. 가격 변경
4. 카테고리 관리
5. 테이블 추가/수정/비활성화
6. 테이블 배치 편집
7. 배치 저장 API 연동
```

## Phase 4: 매출 조회 개발

```text
1. 일별 매출 조회
2. 주별 매출 조회
3. 월별 매출 조회
4. 기간별 매출 조회
5. 최대 3개월 조회 제한
6. 매출 요약 표시
7. 매출 상세 그리드
8. 페이지네이션 25/50/100건
```

## Phase 5: 엑셀 및 백업

```text
1. 엑셀 다운로드 API 개발
2. 매출 요약 시트 생성
3. 매출 상세 시트 생성
4. 메뉴별 판매량 시트 생성
5. 영업 마감 기능 개발
6. DB 자동 백업 기능 개발
7. 백업/복원 기능 개발
```

## Phase 6: 패키징 및 테스트

```text
1. React 빌드
2. FastAPI 정적 파일 서빙 구성
3. PyInstaller EXE 패키징
4. Windows PC 실행 테스트
5. SQLite DB 생성/백업 테스트
6. 동일 네트워크 태블릿 접속 테스트
7. 화면 해상도별 UI 테스트
8. 고령 사용자 기준 사용성 테스트
```

---

## 30. 성공 기준

## 30.1 기능 성공 기준

```text
1. PC에서 EXE 실행만으로 POS가 구동된다.
2. React 화면이 브라우저에 정상 표시된다.
3. SQLite DB에 주문/결제/매출 데이터가 저장된다.
4. 테이블 배치도에서 테이블 클릭 후 주문 입력이 가능하다.
5. 관리자 메뉴에서 테이블 위치를 드래그로 변경하고 저장할 수 있다.
6. 관리자 메뉴에서 메뉴와 가격을 변경할 수 있다.
7. 관리자 메뉴에서 테이블을 추가할 수 있다.
8. 결제 완료 시 매출에 반영된다.
9. 일별/주별/월별/기간별 매출 조회가 가능하다.
10. 기간 조회는 최대 3개월까지만 허용된다.
11. 매출 그리드는 25/50/100건 단위로 표시된다.
12. 조회된 매출 데이터를 엑셀로 다운로드할 수 있다.
13. 태블릿에서 동일 네트워크로 접속할 수 있다.
14. 영업 마감 시 DB 백업이 생성된다.
```

## 30.2 사용성 성공 기준

```text
1. 사용자가 테이블 상태를 색상만 보고 구분할 수 있다.
2. 실제 매장 위치와 유사한 배치도로 테이블을 쉽게 찾을 수 있다.
3. 주문 추가가 3번 이하의 클릭으로 가능하다.
4. 메뉴 가격 변경이 관리자 메뉴에서 1분 이내 가능하다.
5. 매출 조회와 엑셀 다운로드가 관리자 메뉴에서 쉽게 가능하다.
6. 고령 사용자도 주문 입력과 결제 처리를 쉽게 수행할 수 있다.
```

---

## 31. 최종 개발 방향

본 프로젝트는 다음 구조로 개발한다.

```text
Python FastAPI Backend
+
React Frontend
+
SQLite Local DB
+
PyInstaller 단일 PC 패키징
+
동일 네트워크 태블릿 접속
+
테이블 배치도 중심 POS UI
```

초기 버전은 다음 기능을 핵심으로 한다.

```text
1. 테이블 배치도 기반 주문 입력
2. 카드형 테이블 현황판
3. 메뉴/가격/테이블 관리자 관리
4. 결제 처리
5. 일별/주별/월별/기간별 매출 조회
6. 매출 그리드 페이지네이션
7. 엑셀 다운로드
8. SQLite DB 백업
9. Windows PC 패키징
```

이 구조를 적용하면 개인 가게에서 별도 클라우드 서버 없이 PC 한 대로 운영 가능한 경량 POS 시스템을 구축할 수 있다.

또한 실제 매장 배치도를 기반으로 테이블을 선택할 수 있으므로, 고령 사용자나 신규 직원도 테이블 위치를 직관적으로 이해하고 사용할 수 있다.
