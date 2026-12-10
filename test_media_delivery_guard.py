import unittest
from media_delivery_guard import validate_name,validate_delivery,sha256_bytes,delivery_plan,verify_copy

A=sha256_bytes(b"synthetic media A")
B=sha256_bytes(b"synthetic media B")
class DeliveryTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate_delivery("input.mp4","video","Output.mp4"),"Output.mp4")
    def test_names(self):
        for name in ("../a.mp4","a/b.mp4","a\\b.mp4","C:a.mp4","a.mp4 ",".a.mp4","a.exe","CON.mp4","LPT1.jpg","NUL.foo.jpg","x"*152+".mp4",None):
            with self.subTest(name=name),self.assertRaises(ValueError):validate_name(name)
    def test_categories(self):
        for cat in ("other","image",None):
            with self.assertRaises(ValueError):validate_delivery("a.mp4",cat,"b.mp4")
    def test_extension(self):
        with self.assertRaises(ValueError):validate_delivery("a.jpg","image","b.png")
    def test_new(self):
        self.assertEqual(delivery_plan("a.mp4","video","b.mp4",A,{}),{"name":"b.mp4","state":"new"})
    def test_reuse(self):
        self.assertEqual(delivery_plan("a.mp4","video","b.mp4",A,{"B.mp4":A}),{"name":"B.mp4","state":"reuse"})
    def test_collision(self):
        self.assertEqual(delivery_plan("a.mp4","video","b.mp4",A,{"b.mp4":B}),{"name":"b - "+A[:8]+".mp4","state":"new"})
    def test_secondary_collision(self):
        name="b - "+A[:8]+".mp4"
        self.assertEqual(delivery_plan("a.mp4","video","b.mp4",A,{"b.mp4":B,name:B})["state"],"conflict")
        self.assertEqual(delivery_plan("a.mp4","video","b.mp4",A,{"b.mp4":B,name:A})["state"],"reuse")
    def test_long_collision(self):
        name="a"*147+".mp4"
        result=delivery_plan("a.mp4","video",name,A,{name:B})
        self.assertLessEqual(len(result["name"]),151)
    def test_invalid_inventory(self):
        for inv in (None,{"b.mp4":"wrong"},{"b.mp4":A,"B.mp4":B},{"../a.mp4":A}):
            with self.assertRaises(ValueError):delivery_plan("a.mp4","video","b.mp4",A,inv)
    def test_invalid_hash(self):
        for v in (None,"",1,"z"*64):
            with self.assertRaises(ValueError):delivery_plan("a.mp4","video","b.mp4",v,{})
    def test_verify_copy(self):
        self.assertTrue(verify_copy(A,A))
        self.assertFalse(verify_copy(A,B))
        self.assertFalse(verify_copy("wrong","wrong"))
    def test_no_mutation(self):
        inv={"b.mp4":B}
        delivery_plan("a.mp4","video","b.mp4",A,inv)
        self.assertEqual(inv,{"b.mp4":B})
if __name__=="__main__":unittest.main()