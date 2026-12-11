import unittest
from workshop import connect,initialize,query_blocks,constraint_examples,normalization

class SQLTests(unittest.TestCase):
    def setUp(self):self.db=connect();initialize(self.db)
    def tearDown(self):self.db.close()
    def test_tables_and_relations(self):
        for table in ['clients','technicians','work_orders','work_logs']:
            self.assertGreaterEqual(self.db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0],10)
        self.assertEqual(self.db.execute('PRAGMA foreign_keys').fetchone()[0],1)
        self.assertFalse(self.db.execute('PRAGMA foreign_key_check').fetchall())
    def test_constraints_all_fail_and_no_changes(self):
        output=constraint_examples(self.db)
        for text in ['PRIMARY KEY','FOREIGN KEY','NOT NULL','UNIQUE']:
            if text=='PRIMARY KEY':self.assertIn('clients.id',output)
            else:self.assertIn(text,output)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM clients').fetchone()[0],10)
    def test_queries_and_outer_join(self):
        blocks=query_blocks();self.assertEqual(len(blocks),10);results=[]
        for block in blocks:results.append(self.db.execute(block).fetchall())
        self.assertEqual(len(results[2]),12);self.assertEqual(len(results[4]),15)
        self.assertEqual([r[0] for r in results[4] if r[2] is None],[8,9,10])
        self.assertEqual(self.db.execute('SELECT status FROM work_orders WHERE id=1').fetchone()[0],'done')
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM work_logs').fetchone()[0],19)
    def test_normalization_rolls_back(self):
        self.assertIn('불일치',normalization(self.db))
        self.assertEqual(self.db.execute('SELECT label FROM clients WHERE id=1').fetchone()[0],'가상 현장 01')
if __name__=='__main__':unittest.main()
