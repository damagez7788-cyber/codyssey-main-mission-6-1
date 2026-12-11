# 현장 작업 SQL 실습

강준권 · 코디세이 본과정 6-1. 작성·실행 지원: 루미짱(Codex).
실제 고객·직원 데이터가 없는 가상 현장과 작업 기록을 사용합니다.

## 실행 순서와 명령 해석

```sh
python3 workshop.py --write-evidence
python3 -m unittest discover -s tests -v
```

첫 명령은 새 메모리 DB를 만들고 schema.sql → sample_data.sql → 제약·정규화 관찰 → queries.sql 순으로 실행합니다. `--write-evidence`는 실제 결과를 evidence/sql-results.txt와 observations.md에 기록합니다. 기존 DB를 삭제하거나 수정하지 않습니다. 둘째 명령은 tests 폴더를 찾아 자동 검사를 실행합니다. `OK`는 통과, `FAILED`는 실패입니다. Windows에서는 Python 실행기 이름에 따라 python3 대신 python을 사용합니다.

SQL을 별도 도구에서 실행하려면 새 학습용 SQLite DB에서 schema.sql → sample_data.sql → queries.sql 순으로 실행하세요. 모든 연결에 `PRAGMA foreign_keys=ON`이 필요합니다. Q09·Q10은 UPDATE·DELETE라 표본이 바뀝니다. 기존 업무 DB에서 실행하지 않습니다. 한 번 실행한 결과를 재현할 때는 새 DB를 만듭니다.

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
