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
