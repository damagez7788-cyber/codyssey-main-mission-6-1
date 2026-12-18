# 현장 작업 SQL 실습

강준권 · 코디세이 본과정 6-1.
실제 고객·직원 데이터가 없는 가상 현장과 작업 기록을 사용합니다.

## 과제 목표와 확인 위치

한 현장에서 작업을 두 번 했을 때 현장 이름은 한 번만 고치고, 작업 시간은 두 건을 합산할 수 있도록 표를 나눴습니다. 아래 예시는 모두 가상 현장과 작업 기록을 사용합니다.

### 1. 같은 현장 이름을 여러 곳에 적으면 생기는 문제

작업마다 현장 이름을 복사해 두고 한 줄만 수정해 봤습니다. 같은 `SITE-01`인데도 한 줄에는 새 이름, 다른 줄에는 옛 이름이 남았습니다. 이렇게 같은 정보가 서로 달라지는 문제를 **갱신 이상**이라고 합니다.

**구현 내용 및 확인 방법**

현장 이름을 `clients` 표에 한 번만 적고 작업에는 현장 번호를 저장했습니다. 관찰 기록에서 수정 전후를 비교하면 현장 이름 한 곳을 바꾼 뒤 작업 1번과 8번에 같은 새 이름이 표시됩니다.

**관련 소스코드**

- [한 줄만 바꾸는 실험 · `workshop.py` 35~41줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/workshop.py#L35-L41)
- [분리 전후 결과 · `observations.md` 22~30줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/observations.md?plain=1#L22-L30)

### 2. 잘못된 입력을 거절하는 네 가지 규칙

**기본 키**는 각 행의 고유 번호이므로 이미 있는 현장 번호 1을 다시 넣을 수 없습니다. **외래 키**는 다른 표에 있는 번호를 참조하므로 존재하지 않는 작업 999번에 기록을 붙일 수 없습니다.

**NOT NULL**은 현장 이름을 빠뜨려 `NULL`로 넣는 것을 막습니다. **UNIQUE**는 현장 번호가 달라도 `SITE-01`처럼 이미 사용한 코드가 다시 들어오는 것을 막습니다.

**구현 내용 및 확인 방법**

거부 기록에서 기본 키 중복과 현장 코드 중복은 모두 `UNIQUE constraint failed`로 표시됩니다. 오류 끝의 `clients.id`와 `clients.code`를 보면 어느 값이 겹쳤는지 구별할 수 있습니다.

**관련 소스코드**

- [현장과 작업 기록의 입력 규칙 · `schema.sql` 2~26줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/schema.sql#L2-L26)
- [네 가지 입력과 오류 · `observations.md` 12~19줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/observations.md?plain=1#L12-L19)

### 3. 현장 업무를 기준으로 표를 나눈 이유

현장별로 예정된 업무량을 파악하고, 누가 작업을 맡았으며 실제로 몇 분이 걸렸는지 확인하고 싶었습니다. 현장과 담당자는 여러 작업에 반복해서 등장하므로 각각 별도 표에 두었습니다. 작업 한 건에 기록을 여러 번 남길 수 있어 예상 시간은 작업에, 실제 시간은 작업 기록에 넣었습니다.

**구현 내용 및 확인 방법**

`work_orders`에서 현장 번호와 담당자 번호를 확인합니다. Q06은 현장별 예상 시간을 더하고, Q07은 작업별 실제 기록을 더해 60분이 넘는 작업만 찾습니다. 두 결과는 합산하는 시간과 묶는 기준이 다릅니다.

**관련 소스코드**

- [네 표의 구조 · `schema.sql` 3~26줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/schema.sql#L3-L26)
- [예상 시간과 기록 시간 집계 · `queries.sql` 28~36줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/queries.sql#L28-L36)

### 4. 한 현장에 여러 작업을 연결하는 1대다 관계

현장 하나에 작업이 여러 건 속할 수 있는 관계를 **1대다(1:N)**라고 합니다. 작업마다 `client_id`에 현장 번호를 적어 두면 이 번호를 통해 어느 현장의 작업인지 알 수 있습니다.

**구현 내용 및 확인 방법**

샘플에서 작업 1번과 8번의 두 번째 값이 모두 1입니다. 두 작업의 예상 시간은 각각 30분과 100분입니다. Q03에서 두 작업의 현장 이름이 같고 Q06에서 1번 현장이 2건, 총 130분으로 나오는지 확인합니다.

**관련 소스코드**

- [네 표의 연결 관계 그림 · `erd.svg`](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/erd.svg)
- [현장 1번 · `sample_data.sql` 2줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/sample_data.sql#L2)
- [두 작업의 현장 번호 · `sample_data.sql` 22~29줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/sample_data.sql#L22-L29)
- [연결과 합계 결과 · `evidence/sql-results.txt` 8~11줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/evidence/sql-results.txt#L8-L11)

### 5. 조회부터 수정과 삭제까지 SQL을 사용한 목적

**조회**로 진행 중인 작업을 예상 시간이 긴 순서로 찾고, **조인**으로 작업 제목 옆에 현장 이름을 붙였습니다. 작업이 없는 현장까지 보려면 `LEFT JOIN`을 사용합니다. **집계**로 현장별 업무량을 구하고, **서브쿼리**로 전체 평균을 먼저 계산해 평균보다 오래 걸릴 것으로 예상되는 작업을 골랐습니다.

**구현 내용 및 확인 방법**

학습용 데이터의 Q09는 1번 작업 상태를 완료(`done`)로 바꿉니다. Q10은 8번 작업에 달린 기록 중 20번만 지우므로 8번 작업 자체는 남습니다. 결과 마지막 두 줄에서 변경된 작업 번호와 삭제된 기록 번호를 확인합니다.

**관련 소스코드**

- [조회와 조인 · `queries.sql` 3~26줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/queries.sql#L3-L26)
- [집계와 평균 비교 · `queries.sql` 28~41줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/queries.sql#L28-L41)
- [수정과 삭제 · `queries.sql` 43~51줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/queries.sql#L43-L51)
- [실행 결과 · `evidence/sql-results.txt` 6~15줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/evidence/sql-results.txt#L6-L15)

## 실행 순서와 명령 해석

```sh
python3 workshop.py --write-evidence
python3 -m unittest discover -s tests -v
```

첫 명령은 새 메모리 DB를 만들고 schema.sql → sample_data.sql → 제약·정규화 관찰 → queries.sql 순으로 실행합니다. `--write-evidence`는 실제 결과를 evidence/sql-results.txt와 observations.md에 기록합니다. 기존 DB를 삭제하거나 수정하지 않습니다. 둘째 명령은 tests 폴더를 찾아 자동 검사를 실행합니다. `OK`는 통과, `FAILED`는 실패입니다. Windows에서는 Python 실행기 이름에 따라 python3 대신 python을 사용합니다.

SQL을 별도 도구에서 실행하려면 새 학습용 SQLite DB에서 schema.sql → sample_data.sql → queries.sql 순으로 실행하세요. 모든 연결에 `PRAGMA foreign_keys=ON`이 필요합니다. Q09·Q10은 UPDATE·DELETE라 표본이 바뀝니다. 기존 업무 DB에서 실행하지 않습니다. 한 번 실행한 결과를 재현할 때는 새 DB를 만듭니다.

## 모든 컬럼의 타입과 제약 선택 이유

| 컬럼 | 타입·패턴·제약 | 이유 |
| --- | --- | --- |
| clients.id | INTEGER PRIMARY KEY | 이름을 바꿔도 작업에 연결하는 숫자 식별자는 유지 |
| clients.code | TEXT NOT NULL UNIQUE | 영문·숫자 및 앞자리 0을 유지하며 운영 코드 중복과 공란(Null)을 차단. 해당 패턴의 별도 CHECK는 없음 |
| clients.label | TEXT NOT NULL | 한글 등을 포함한 고객 표기. 고객 이름이 서로 같을 수 있어 유일 조건 없음 |
| technicians.id | INTEGER PRIMARY KEY | 같은 이름을 가진 담당자도 안정된 정수 키로 구별 |
| technicians.code | TEXT NOT NULL UNIQUE | 운영에서 쓰는 문자·숫자 코드를 데이터 중복 없이 보관 |
| technicians.label | TEXT NOT NULL | 담당자 표시 이름은 문자열, 누락(Null)은 막고 동명이인은 허용 |
| work_orders.id | INTEGER PRIMARY KEY | 작업 기록에서 참조할 고유한 내부 번호. 생성 순번으로도 조회 가능 |
| work_orders.client_id | INTEGER NOT NULL REFERENCES clients(id) ON DELETE RESTRICT | 고객 키와 타입을 맞추고 미등록 고객이나 진행 작업의 고아 레코드를 방지 |
| work_orders.technician_id | INTEGER NOT NULL REFERENCES technicians(id) ON DELETE RESTRICT | 배정 담당자가 존재하도록 제약을 걸고 배정 이력을 보호 |
| work_orders.title | TEXT NOT NULL | 작업 설명으로 사용하므로 문자열이며 제목 누락(Null)을 차단 |
| work_orders.status | TEXT NOT NULL CHECK | scheduled, in_progress, done만 허용해 집계에서 상태 철자 차이가 생기지 않게 함 |
| work_orders.estimated_minutes | INTEGER NOT NULL CHECK > 0 | 예상 시간을 분 단위 양의 정수로 저장해 비교·합계·정렬을 단순화 |
| work_logs.id | INTEGER PRIMARY KEY | 같은 작업과 같은 메모가 있어도 개별 기록을 고유하게 조회 |
| work_logs.order_id | INTEGER NOT NULL REFERENCES work_orders(id) ON DELETE CASCADE | 모든 작업 기록은 실제 작업에 속하며 학습용 작업을 삭제하면 연결 기록도 정리 |
| work_logs.note | TEXT NOT NULL | 작업의 짧은 설명으로 쓰는 문자열. 길이 제한은 스키마에서 별도 강제하지 않음 |
| work_logs.minutes | INTEGER NOT NULL CHECK > 0 | 실제 소요시간을 양의 분 단위로 모아 작업별 합계와 비교에 사용 |

프로덕션에서 **가장 먼저 지킬 제약은 work_orders.client_id의 FOREIGN KEY**입니다. 예를 들어 아직 설치 일정이 남은 고객을 삭제하면 작업이 고아가 되어 고객과의 연결이 필요한 일정·연락·정산에서 행이 빠질 수 있습니다. customer id를 NOT NULL로 강제하고 실제 clients(id)를 요구하며 ON DELETE RESTRICT로 고객 삭제를 먼저 거부합니다. 고객 삭제 요청이 오면 업무 기록을 확인한 후 승인된 보관 절차를 따릅니다. 이 제약의 보호 여부는 실제 존재하지 않는 고객 ID 삽입을 거부하는 테스트와 [조인 누락 재현 결과](evidence/constraints-recheck.md)로 확인했습니다.

## 관계와 제약

```mermaid
erDiagram
  CLIENTS ||--o{ WORK_ORDERS : requests
  TECHNICIANS ||--o{ WORK_ORDERS : handles
  WORK_ORDERS ||--o{ WORK_LOGS : records
```

| 테이블 | 주요 필드·제약 | 표본 행 수 |
|---|---|---:|
| clients | id PK, code NOT NULL UNIQUE, label NOT NULL | 10 |
| technicians | id PK, code NOT NULL UNIQUE, label NOT NULL | 10 |
| work_orders | id PK, client_id FK, technician_id FK, title/status/estimated_minutes NOT NULL | 12 |
| work_logs | id PK, order_id FK, note/minutes NOT NULL | 20 |

작업을 가진 현장·담당자 삭제는 RESTRICT, 작업 삭제 시 하위 기록은 CASCADE입니다. 미배정 현장도 표본에 포함합니다. 상태는 scheduled/in_progress/done만, 시간은 양수만 허용합니다. ERD 필드 설명은 이 표와 schema.sql을 함께 봅니다.

## 질의 10개

Q01·Q02는 WHERE/ORDER BY/LIMIT 단순 질의, Q03·Q04는 INNER JOIN, Q05는 LEFT JOIN, Q06·Q07은 GROUP BY 집계, Q08은 서브쿼리, Q09는 UPDATE, Q10은 DELETE입니다. 한 질의를 중복 분류하지 않았습니다. 각각의 업무 질문·목적은 queries.sql 상단 주석, 실제 결과는 evidence/sql-results.txt에 있습니다. Q03과 Q05는 같은 테이블을 비교해 작업 없는 부모가 LEFT에서만 나오는 차이를 확인합니다.

## 이해 확인

- clients와 work_orders를 나누면 같은 이름을 여러 곳에서 고칠 필요가 없는 이유는?
- PK/UNIQUE/NOT NULL/FK는 각각 어떤 잘못된 데이터를 막나요?
- LEFT JOIN의 15행이 현장 15개를 뜻하지 않는 이유는?
- WHERE와 HAVING은 언제 적용되나요?
- DELETE CASCADE와 RESTRICT를 다르게 고른 이유는?

SQLite는 별도 서버 없이 재현하기 쉬워 선택했습니다. ORM·VIEW·프로시저·트리거를 사용하지 않습니다. 보너스 인덱스 성능 비교는 필수 범위에 포함하지 않았습니다. 코디세이 공식 평가 요청은 별도 단계입니다.

## 가장 먼저 보호할 무결성 제약

현장 작업 DB에서는 work_orders.client_id의 외래 키를 우선 보호합니다. 유효한 고객이 없는 작업은 연락·배정·청구에서 주인을 찾을 수 없고 INNER JOIN 집계에서 누락될 수 있습니다. NOT NULL로 미입력도 차단하고 ON DELETE RESTRICT로 작업이 남아 있는 고객의 삭제도 차단합니다. 어떤 제약이든 동일하다는 뜻은 아니며, 고객 없는 작업이 실제 배정에서 유실되는 위험을 먼저 막는 선택입니다. work_logs.order_id는 작업에 속하는 1:N 관계라 부모 삭제 시 연결된 실습 기록을 함께 삭제합니다.

clients와 technicians는 INTEGER 식별자와 TEXT 업무 코드/이름, work_orders는 INTEGER FK·분 단위 정수·TEXT 상태/설명, work_logs는 INTEGER 작업 FK·분 단위 정수·TEXT 내용을 사용합니다. 고객 이름을 바꿀 때 고객 행 1건만 수정하면 여러 작업에서 같은 이름을 유지하는 정규화 구조입니다. LEFT JOIN에서 작업 없는 고객도 표시하려면 COUNT(work_orders.id)를 사용하고 NULL은 세지 않습니다. INNER JOIN에서는 그 고객 자체가 제외됩니다. 서브쿼리의 중간 결과·조회 횟수는 EXPLAIN QUERY PLAN으로 확인하며 연결 열에 인덱스를 검토합니다.

[쿼리 결과](evidence/sql-results.txt)와 [실제 제약 오류 및 깨진 조인 재현](evidence/constraints-recheck.md)는 운영자가 작업 조회·정체 확인, 관리자가 고객별 건수와 시간 합계를 보는 데 사용합니다. 깨진 화면을 설명할 때는 테스트 복사본에서 외래 키 검사 비활성 상황을 별도로 재현하고 LEFT JOIN의 NULL과 INNER JOIN에서 사라지는 행을 비교합니다. 실제 DB에는 PRAGMA foreign_keys = ON을 새 연결마다 실행합니다. PostgreSQL은 해당 PRAGMA 없이 FK를 강제하고, MySQL도 지원 엔진에서 FK를 강제하며 자동 증가 및 문자열 타입 구문이 다릅니다. 실패 시험 뒤 해당 트랜잭션은 롤백하고 다음 실습용 원본을 보존합니다.
