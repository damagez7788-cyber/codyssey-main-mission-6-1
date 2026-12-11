# SQL 관찰 기록

강준권 · Python 표준 sqlite3로 새 메모리 DB에서 실제 실행했습니다.

## DB 선택

별도 서버 없이 재현 가능한 SQLite를 선택했습니다. schema와 RETURNING은 SQLite용이며 다른 DB 제품에 그대로 호환된다고 주장하지 않습니다. ORM·VIEW·트리거·프로시저는 사용하지 않았습니다.

## 제약 위반의 실제 오류

```text
PK: INSERT INTO clients VALUES (1,'DIFFERENT','dup')
  -> UNIQUE constraint failed: clients.id
FK: INSERT INTO work_logs VALUES (999,999,'missing',1)
  -> FOREIGN KEY constraint failed
NOT NULL: INSERT INTO clients VALUES (999,'NEW',NULL)
  -> NOT NULL constraint failed: clients.label
UNIQUE: INSERT INTO clients VALUES (999,'SITE-01','dup')
  -> UNIQUE constraint failed: clients.code
```

## 정규화 전후 실제 관찰

```text
중복 저장: [(1, 'SITE-01', '가상 현장 01'), (2, 'SITE-01', '가상 현장 01')]
한 행만 수정해 불일치: [(1, 'SITE-01', '변경된 가상 현장'), (2, 'SITE-01', '가상 현장 01')]
분리 후 clients 한 행만 수정해 함께 일치: [(1, 'SITE-01', '변경된 가상 현장'), (8, 'SITE-01', '변경된 가상 현장')]
```

flat_orders에는 같은 현장 이름이 반복되어 한 행만 수정하면 불일치합니다. clients로 현장 정보를 분리하고 work_orders에서 FK로 참조하면 현장 이름 한 곳을 고쳐 연결된 작업 모두에 반영됩니다. 실습은 SAVEPOINT로 되돌려 원래 표본을 보존했습니다.

## INNER와 LEFT의 차이

같은 clients/work_orders의 Q03과 Q05를 비교합니다. INNER 12행, LEFT 15행이며 작업 없는 8·9·10번 현장도 LEFT에 나타납니다. 행 수는 현장 개수와 다릅니다. 한 현장에 작업 여러 개가 있으면 여러 행입니다.
