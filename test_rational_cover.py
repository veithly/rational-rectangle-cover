import itertools
import random
import unittest
from fractions import Fraction as F
from rational_cover import uncovered_witness

def valid(p,box):
    x,y=p; a,b,c,d=box
    return a<=x<=c and b<=y<=d

def oracle(domain, boxes):
    # Subdivide the plane along every endpoint in both axes; sample all
    # resulting open/closed Cartesian cells intersected with the diagonal half-plane.
    a,b,c,d=domain
    events=sorted({a,b,c,d,*[t for box in boxes for t in box]})
    atoms=[(q,q) for q in events]+list(zip(events,events[1:]))
    for xl,xr in atoms:
        for yl,yr in atoms:
            if xl==xr and yl==yr:
                x,y=xl,yl
            elif xr<=yl:
                continue
            else:
                x=min(xr,(xr+max(xl,yl))/2) if xl!=xr else xl
                y=min(yr,(yl+min(yr,x))/2) if yl!=yr else yl
            if y<=x and valid((x,y),domain) and not any(valid((x,y),box) for box in boxes):
                return x,y
    return None

class Tests(unittest.TestCase):
    def compare(self,d,b):
        raw=uncovered_witness(d,b)
        self.assertEqual(raw is None,oracle(d,b) is None,(d,b,raw))
        if raw is not None:
            self.assertTrue(valid(raw,d) and raw[1]<=raw[0])
            self.assertFalse(any(valid(raw,z) for z in b))
            self.assertTrue(all(isinstance(t,F) for t in raw))
    def test_all_pairs(self):
        i=[F(-1),F(0),F(2)]
        ranges=list(itertools.combinations_with_replacement(i,2))
        boxes=[(a,b,c,d) for (a,c),(b,d) in itertools.product(ranges,repeat=2)]
        for dom in boxes:
            for pair in itertools.combinations_with_replacement(boxes,2):
                self.compare(dom,pair)
    def test_seeded(self):
        rng=random.Random(20261221)
        for _ in range(2500):
            def box():
                pts=[F(rng.randint(-9,9), rng.randint(1,9)) for _ in range(4)]
                a,b=sorted(pts[:2]); c,d=sorted(pts[2:]); return a,c,b,d
            self.compare(box(),[box() for _ in range(rng.randrange(9))])
    def test_large(self):
        n=10000; d=(0,0,n,n)
        strips=[(i,0,i+1,n) for i in range(n)]
        self.assertIsNone(uncovered_witness(d,strips))
        del strips[437]
        x,y=uncovered_witness(d,strips)
        self.assertTrue(437<x<438 and y<=x)
    def test_errors(self):
        with self.assertRaises(ValueError):
            uncovered_witness((2,0,1,2),[])

if __name__=='__main__': unittest.main()
