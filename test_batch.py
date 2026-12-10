import unittest
from media_delivery_guard import plan_batch
def req(d):return dict(source_name="source.mp4",category="video",name="demo.mp4",digest=d)
class Tests(unittest.TestCase):
    def test_duplicate(self):
        r=plan_batch([req("a"*64),req("a"*64)],{})
        self.assertEqual([p["state"] for p in r["plans"]],["new","reuse"]);self.assertEqual(r["writes"],0)
    def test_collision(self):
        r=plan_batch([req("a"*64),req("b"*64)],{})
        self.assertNotEqual(r["plans"][0]["name"],r["plans"][1]["name"])
    def test_second_collision(self):
        r=plan_batch([req("a"*64),req("b"*64)],{"demo.mp4":"c"*64,"demo - aaaaaaaa.mp4":"d"*64})
        self.assertEqual(r["conflicts"],1)
    def test_no_mutation(self):
        d={};plan_batch([req("a"*64)],d);self.assertEqual(d,{})