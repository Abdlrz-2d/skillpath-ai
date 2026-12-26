import unittest
import app as a


class Tests(unittest.TestCase):
    def test_demo(self):
        self.assertEqual(len(a.shortlist(a.read(a.Path("demo.csv")))),12)

    def test_gain(self):
        jobs = {"1":("a",{"Python","SQL"}),"2":("b",{"SQL","Git"})}
        self.assertEqual(list(a.plan(jobs,{"Python"})),[("SQL",1,1.),("Git",1,.5)])

    def test_escape(self):
        self.assertNotIn("<script>bad",a.render({"1":("<script>bad",{"C++"})},set()))

    def test_sqlite(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = a.Path(d)/"x.db"
            db = a.sqlite3.connect(path)
            db.execute("CREATE TABLE job_postings AS SELECT '01' id, 'Engineer' title, 'SQL' description")
            db.commit()
            db.close()
            self.assertEqual(a.shortlist(a.read(path))["01"][1], {"SQL"})
