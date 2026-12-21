"""Exact coverage of an axis-aligned closed rectangle clipped by y <= x."""
from fractions import Fraction

def _box(rect):
    x0, y0, x1, y1 = (Fraction(c) for c in rect)
    if x0 > x1 or y0 > y1:
        raise ValueError("rectangle bounds must be ordered")
    return x0, y0, x1, y1

class _Tree:
    def __init__(self, n):
        self.n = n
        self.base = [0] * (4*n)
        self.low = [0] * (4*n)

    def add(self, a, b, value):
        def visit(i,l,r):
            if a <= l and r <= b:
                self.base[i] += value
                self.low[i] += value
                return
            m = (l+r)//2
            if a <= m: visit(2*i,l,m)
            if b > m: visit(2*i+1,m+1,r)
            self.low[i] = self.base[i] + min(self.low[2*i],self.low[2*i+1])
        visit(1,0,self.n-1)

    def first_zero(self):
        if self.low[1] != 0:
            return None
        i,l,r = 1,0,self.n-1
        while l < r:
            m = (l+r)//2
            if self.low[2*i] <= self.low[2*i+1]:
                i,r = 2*i,m
            else:
                i,l = 2*i+1,m+1
        return l

def uncovered_witness(domain, rectangles):
    """Return an exact (x,y) point not covered, or None if wholly covered.

    Boxes use (xmin,ymin,xmax,ymax). Coordinates accept Fraction, exact
    integer, or rational string. Python floats convert to exact binary
    rational values, not the rational their numeric display may suggest.
    """
    x0,y0,x1,y1 = _box(domain)
    if y0>x1:
        return None
    x0 = max(x0,y0)
    y1 = min(y1,x1)
    start, end = {}, {}
    ys = {y0,y1}
    for rect in rectangles:
        a,b,c,d = _box(rect)
        a,b,c,d = max(a,x0),max(b,y0),min(c,x1),min(d,y1)
        if a>c or b>d:
            continue
        start.setdefault(a,[]).append((b,d))
        end.setdefault(c,[]).append((b,d))
        ys.update((b,d))
    ys = sorted(ys)
    idx = {v:2*i for i,v in enumerate(ys)}
    xs = sorted({x0,x1,*start,*end} | {y for y in ys if x0<=y<=x1})
    tree = _Tree(2*len(ys)-1)
    def test(x):
        k = tree.first_zero()
        if k is None:
            return None
        lo = ys[k//2]
        if k % 2:
            hi = min(x,ys[k//2+1])
            return (x,(lo+hi)/2) if lo < hi else None
        return (x,lo) if lo <= x else None
    for i,x in enumerate(xs):
        for b,d in start.get(x,()):
            tree.add(idx[b],idx[d],1)
        w = test(x)
        if w is not None: return w
        for b,d in end.get(x,()):
            tree.add(idx[b],idx[d],-1)
        if i+1<len(xs):
            w = test((x+xs[i+1])/2)
            if w is not None: return w
    return None
