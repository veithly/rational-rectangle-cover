# Rational rectangle cover
Dependency-free exact coverage checker for a closed rectangle intersected with the half-plane `y <= x`. Each covering rectangle is closed. Boxes may be points, segments or ordinary rectangles. Returns a concrete rational point missed by every box, or `None` when covered (including an empty domain).

```python
from rational_cover import uncovered_witness
from fractions import Fraction

assert uncovered_witness((0, 0, 1, 1), [(0, 0, 1, 1)]) is None
x, y = uncovered_witness((0, 0, 1, 1), [(0, 0, "1/3", 1)])
assert x > Fraction(1, 3) and y <= x
```

Use `(xmin, ymin, xmax, ymax)` tuples. Coordinates accept integers, `Fraction` values, and strings such as `"3/7"`. Floats are interpreted as their exact binary rational values: use strings for intended exact decimal values. Bounds must be ordered. Uses Python 3.8+ standard library only.

## Method and correctness
1. Clip to the domain's bounding rectangle, then build an event set of covering-box horizontal coordinates, domain ends, and vertical-coordinate levels that lie in the horizontal range.
2. Split the vertical axis into singleton ends and open intervals. A closed box's vertical interval covers one contiguous block of these atoms. Maintain exact multiplicity minima with a lazy segment tree.
3. Test each horizontal event after adding box starts but before removing box ends, then test one midpoint in the next open horizontal interval. The lowest uncovered vertical atom, if any, is found in logarithmic time. A singleton yields a witness if its ordinate is at most the current abscissa; an open vertical atom yields a witness precisely when its lower end is strictly below the current abscissa. If the first uncovered vertical atom cannot intersect the clipped cross-section, none after it can. On any open horizontal interval, the active box set is fixed, and the diagonal crosses no atom endpoint. Thus a sample is sufficient for the entire interval. Explicit singleton tests handle closed endpoints and degenerate boxes.
   
For `n` covering boxes the algorithm uses `O(n log n)` rational operations and `O(n)` storage. Bit complexity also depends on coordinate numerators and denominators.

## Tests
Run `python -B -m unittest -v`. The independent oracle samples every Cartesian arrangement cell intersected with the half-plane and checks direct box membership. Tests include 23,976 exhaustive two-box covers, 2,500 seeded arbitrary rational cases, and 10,000-strip scaling examples.
