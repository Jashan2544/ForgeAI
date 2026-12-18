from unittest import TestCase
from unittest.mock import patch
from forgeai import ingest, words
import planner

class FactoryPlanTests(TestCase):
    def setUp(self):
        self.docs=ingest({"faq.txt":b"Shipping takes one day.","items.csv":b"SKU,Price\nA100,22"})

    def test_partial(self):
        p=planner.interview("Shipping and astronomy")
        result=planner.coverage(p,self.docs,{},words,"",None)
        self.assertEqual(result[0]["sources"],["C1"])
        self.assertEqual(result[1]["status"],"unverified")
        self.assertIn("astronomy",planner.prompt("Shipping and astronomy",p,result,{}))

    def test_restricted_tools(self):
        self.assertEqual(planner.select_tools("Shipping, no calculator",self.docs),{})
        self.assertEqual(set(planner.select_tools("SKU prices, compute totals and current date",self.docs)),{"csv","calculator","date"})

    def test_invalid_json(self):
        with patch("local_ai.api",return_value={"message":{"content":"broken"}}):
            p=planner.interview("Shipping","test")
            self.assertIn("rules",p["method"])
            self.assertLessEqual(len(p["questions"]),5)
