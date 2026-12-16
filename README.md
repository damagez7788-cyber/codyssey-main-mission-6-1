# 현장 작업 SQL 실습

강준권 · 코디세이 본과정 6-1.
실제 고객·직원 데이터가 없는 가상 현장과 작업 기록을 사용합니다.

## 과제 목표와 확인 위치

아래는 과제에서 연습하는 내용을 구현과 실행 기록에 연결한 설명입니다. 각 항목 끝에서 평가자에게 보여줄 자료를 바로 열 수 있습니다.

### 1. 테이블을 나누고 키로 연결하기

현장·담당자·작업·작업 기록을 따로 관리하고 번호로 연결했습니다. 기본 키는 행의 이름표이고, 외래 키는 연결 대상이 실제로 존재하는지 확인합니다.

**평가자에게 보여줄 곳**

관계 그림과 스키마에 표시한 기본 키·외래 키를 가리킵니다. [테이블 정의](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/schema.sql) · [관계 그림](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/erd.svg)

### 2. 제약으로 잘못된 저장을 막기

중복 코드, 필수 값 누락, 존재하지 않는 연결 같은 잘못된 데이터가 저장되지 않도록 제약을 뒀습니다. 삭제할 때 차단할 관계와 함께 지울 하위 기록도 지정했습니다.

**평가자에게 보여줄 곳**

잘못된 입력이 거부되고 삭제 정책이 검증된 기록을 보여줍니다. [제약 재검증](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/evidence/constraints-recheck.md?plain=1#L5-L11)

### 3. 조회·조인·집계 결과 읽기

조인은 여러 테이블을 연결해 업무 질문에 답하는 방법입니다. INNER JOIN은 연결된 행을, LEFT JOIN은 왼쪽에서 연결 상대가 없는 행도 포함합니다. 집계는 그룹별 합계나 개수를 계산합니다.

**평가자에게 보여줄 곳**

두 조인의 결과를 비교하고 질의 파일에서 집계와 수정·삭제의 위치를 보여줍니다. [질의 10개](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/queries.sql) · [INNER JOIN 결과](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/evidence/sql-results.txt#L8) · [LEFT JOIN 결과](https://github.com/damagez7788-cyber/codyssey-main-mission-6-1/blob/main/evidence/sql-results.txt#L10)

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
