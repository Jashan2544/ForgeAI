import unittest
from unittest.mock import patch
import forgeai as f
import evaluation as ev

class TestEvaluation(unittest.TestCase):
    def setUp(self):
        self.a=dict(chunks=f.ingest({"new.csv":b"SKU,Item,USD\nZ19,Lamp,12.50\nZ20,Chair,15",
                                   "terms.txt":b"Orders above USD 50 require finance approval."}),
                    tools={"csv":1,"calculator":1},model="",threshold=.65,k=2)
    def test_precision(self):
        r=f.answer(self.a,"How much for 3 units of Z19?")
        self.assertEqual(r["total"],"37.50")
        self.assertEqual(r["tools"],["csv","calculator"])
    def test_boundary(self):
        for n,expected in [(4,"does not trigger"),(5,"triggers")]:
            r=f.answer(self.a,f"Do {n} units of Z19 require approval?")
            self.assertIn(expected,r["text"])
            self.assertEqual(r["refs"],["C1","C3"])
    def test_unknown(self):
        for q in ["Z19 warranty?", "Z17 price?", "Z999 Lamp price?"]:
            self.assertEqual(f.answer(self.a,q)["kind"],"refuse")
    def test_ambiguous(self):
        for q in ["Z19 total?", "Z19 and Z20 price?","Cost of -3 units of Z19?"]:
            self.assertEqual(f.answer(self.a,q)["kind"],"clarify")
    def test_permissions(self):
        del self.a["tools"]["calculator"]
        self.assertEqual(f.answer(self.a,"Cost of 4 units of Z19?")["kind"],"refuse")
    def test_regression(self):
        fails=[dict(failure=v) for v in ["miss","miss",None]]
        self.assertFalse(ev.accept(fails,fails[::-1]))
        self.assertFalse(ev.accept(fails,[dict(failure=v) for v in [None,None,"miss"]]))
        self.assertTrue(ev.accept(fails,[dict(failure=None)]*3))
    def test_false_refusal(self):
        t=dict(kind="evidence",id="C1",expected="12.50",q="Z19 price?")
        self.assertEqual(ev.review(self.a,t,dict(kind="refuse",refs=["C1"]),0,{})[0],"false_refusal")
    def test_wrong_price(self):
        t=dict(kind="evidence",id="C1",expected="12.50",q="Z19 price?")
        self.assertEqual(ev.review(self.a,t,dict(kind="evidence",text="Z19 price is 1250",refs=["C1"]),1,{})[0],"incomplete_answer")
    def test_bad_judge(self):
        self.a["judge_model"]="independent"
        with patch("local_ai.api",return_value={"message":{"content":"error"}}):
            t=dict(kind="evidence",id="C1",expected="Lamp",q="Which item?")
            self.assertEqual(ev.review(self.a,t,dict(kind="evidence",text="Lamp",refs=["C1"]),1,{})[0],"judge_error")
