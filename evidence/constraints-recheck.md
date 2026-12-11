# SQLite 조인 및 제약 재검증

메모리 SQLite에서 스키마와 샘플을 불러온 뒤 실패한 작업은 롤백했습니다.

| 제약 | 실행 오류 원문 |
| --- | --- |
| PK | UNIQUE constraint failed: clients.id |
| UNIQUE | UNIQUE constraint failed: clients.code |
| NOT NULL | NOT NULL constraint failed: clients.label |
| FK | FOREIGN KEY constraint failed |
| CHECK | CHECK constraint failed: status IN ('scheduled','in_progress','done') |

- INNER JOIN에서 고객 없는 작업을 볼 때 출력은 [].

- LEFT JOIN에서 고객 없는 작업을 볼 때 출력은 [(99999, None)].

왼쪽 조인 고객별 건수는 다음과 같습니다. 없으면 0이며 행은 유지됩니다.

[(1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (6, 1), (7, 1), (8, 0), (9, 0), (10, 0)]
