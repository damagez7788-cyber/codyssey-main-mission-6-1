"""SQLite 학습: 매번 새 메모리 DB에서 실제 SQL을 실행하고 결과를 기록한다."""
import argparse
import json
import sqlite3
from pathlib import Path

HERE=Path(__file__).resolve().parent
def connect(path=':memory:'):
    db=sqlite3.connect(path);db.execute('PRAGMA foreign_keys=ON');return db
def initialize(db):
    db.executescript((HERE/'schema.sql').read_text(encoding='utf-8'))
    db.executescript((HERE/'sample_data.sql').read_text(encoding='utf-8'));db.commit()
def query_blocks():
    text=(HERE/'queries.sql').read_text(encoding='utf-8')
    return [block for block in text.split(';') if any(line and not line.startswith('--') for line in block.strip().splitlines())]
def run(db):
    output=[]
    output.append(f'SQLite {sqlite3.sqlite_version}; foreign_keys={db.execute("PRAGMA foreign_keys").fetchone()[0]}')
    for table in ['clients','technicians','work_orders','work_logs']:
        output.append(f'{table}: {db.execute("SELECT COUNT(*) FROM "+table).fetchone()[0]} rows')
    for i,block in enumerate(query_blocks(),1):
        cursor=db.execute(block);cols=[d[0] for d in cursor.description] if cursor.description else []
        rows=cursor.fetchall();output.append(f'Q{i:02d} {cols}: {json.dumps(rows,ensure_ascii=False)}')
    db.commit();return '\n'.join(output)
def constraint_examples(db):
    output=[]
    examples=[('PK',"INSERT INTO clients VALUES (1,'DIFFERENT','dup')"),('FK',"INSERT INTO work_logs VALUES (999,999,'missing',1)"),('NOT NULL',"INSERT INTO clients VALUES (999,'NEW',NULL)"),('UNIQUE',"INSERT INTO clients VALUES (999,'SITE-01','dup')")]
    for label,sql in examples:
        db.execute('SAVEPOINT constraint_test')
        try:db.execute(sql);raise AssertionError('Expected failure: '+label)
        except sqlite3.IntegrityError as error:output.append(f'{label}: {sql}\n  -> {error}')
        finally:db.execute('ROLLBACK TO constraint_test');db.execute('RELEASE constraint_test')
    return '\n'.join(output)
def normalization(db):
    db.executescript("CREATE TEMP TABLE flat_orders(id INTEGER,client_code TEXT,client_label TEXT); INSERT INTO flat_orders VALUES(1,'SITE-01','가상 현장 01'),(2,'SITE-01','가상 현장 01');")
    before=db.execute('SELECT * FROM flat_orders').fetchall()
    db.execute("UPDATE flat_orders SET client_label='변경된 가상 현장' WHERE id=1")
    inconsistent=db.execute('SELECT * FROM flat_orders').fetchall()
    db.execute('SAVEPOINT normalized_demo');db.execute("UPDATE clients SET label='변경된 가상 현장' WHERE id=1")
    consistent=db.execute('SELECT w.id,c.code,c.label FROM work_orders w JOIN clients c ON c.id=w.client_id WHERE c.id=1 ORDER BY w.id').fetchall()
    db.execute('ROLLBACK TO normalized_demo');db.execute('RELEASE normalized_demo')
    return f'중복 저장: {before}\n한 행만 수정해 불일치: {inconsistent}\n분리 후 clients 한 행만 수정해 함께 일치: {consistent}'
def main():
    parser=argparse.ArgumentParser(description='새 메모리 DB에서 학습 SQL을 검증합니다.')
    parser.add_argument('--write-evidence',action='store_true',help='실행 결과를 evidence에 저장')
    args=parser.parse_args()
    with connect() as db:
        initialize(db);constraints=constraint_examples(db);normal=normalization(db);report=run(db)
    print(report+'\n\n'+constraints+'\n\n'+normal)
    if args.write_evidence:
        folder=HERE/'evidence';folder.mkdir(exist_ok=True)
        (folder/'sql-results.txt').write_text(report+'\n',encoding='utf-8')
        observations='# SQL 관찰 기록\n\n강준권 · Python 표준 sqlite3로 새 메모리 DB에서 실제 실행했습니다.\n\n## DB 선택\n\n별도 서버 없이 재현 가능한 SQLite를 선택했습니다. schema와 RETURNING은 SQLite용이며 다른 DB 제품에 그대로 호환된다고 주장하지 않습니다. ORM·VIEW·트리거·프로시저는 사용하지 않았습니다.\n\n## 제약 위반의 실제 오류\n\n```text\n'+constraints+'\n```\n\n## 정규화 전후 실제 관찰\n\n```text\n'+normal+'\n```\n\nflat_orders에는 같은 현장 이름이 반복되어 한 행만 수정하면 불일치합니다. clients로 현장 정보를 분리하고 work_orders에서 FK로 참조하면 현장 이름 한 곳을 고쳐 연결된 작업 모두에 반영됩니다. 실습은 SAVEPOINT로 되돌려 원래 표본을 보존했습니다.\n\n## INNER와 LEFT의 차이\n\n같은 clients/work_orders의 Q03과 Q05를 비교합니다. INNER 12행, LEFT 15행이며 작업 없는 8·9·10번 현장도 LEFT에 나타납니다. 행 수는 현장 개수와 다릅니다. 한 현장에 작업 여러 개가 있으면 여러 행입니다.\n'
        (HERE/'observations.md').write_text(observations,encoding='utf-8')
if __name__=='__main__':main()
