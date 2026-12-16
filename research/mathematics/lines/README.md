# A 301-stage finish for no three in line

How many dots can you put on an $n$ by $n$ square grid without three on any straight line? Two per row give a ceiling of $2n$. The challenge is to avoid every sloping line too.

**Proposed lower bound.** For the maximum $F(n)$, our certificate gives

$$
\liminf_{n\to\infty}\frac{F(n)}n
\ \ge\ \frac{591943474096520644013}{377487360000000000000}
\ >\ 1.5681146889.
$$

This is a small improvement of about $0.000004092147$ over the exact mass in [the 98a table, entry NW2026-98a](https://teorth.github.io/optimizationproblems/constants/98a.html) as checked on 16 December 2026. It gives no starting grid size. It does not settle whether $2n$ is always possible.

**Status and dependencies.** Computer-assisted research note, pending external review. We rely on [Theorem 2 of the discrete wavefront preprint](https://arxiv.org/abs/2612.12629) and the original **unpatched** angular estimate for [the 96 by 96 table, Kaw2026-98a](https://doi.org/10.5281/zenodo.25248575). The latter uses the earlier Als2026 certificate below clock 1,900,000 and a new cover at or above that cutoff. Our code checks all line capacities, the exact mass and the entire new angular argument. It does not certify the underlying probabilistic theorem or replay the inherited early sweep.

## Construction

[base.dat](base.dat) is the numerical table from the cited 96 by 96 certificate, file v96_c98a_record.dat. Work in a unit square, describing locations in units of one original cell, so each coordinate runs from 0 to 96. After the dimension, 96 rows give the nonnegative cell heights $h_{ij}$ and 97 rows give nodal clock values. First index is $x$. Interpolate the clock affinely on both triangles of each cell, splitting from lower left to upper right. Use density $h_{ij}/10^5$ before a common multiplier $\lambda=100000073/10^8$.

Each line $i,j,g$ of [sweep.tsv](sweep.tsv) gives one final stage. Take the small square

$$
[91-(i+1)/64,91-i/64]\times[91-(j+1)/64,91-j/64]
$$

and its reflection in $x=y$, counting it once if $i=j$. Add $g/10^5$ to their density before scaling. **Move every site in the affected squares to its designated stage**, including its original mass. Omit boundary sites. The rest keep their original clock order and go first. Within a stage use any fixed tie order. There is no parity condition.

The 578 disjoint interiors contribute a total increment of $31323461/(64^2\,96^2\,10^5)$ before scaling. Add this to $1445165795/(96^2\,10^5)$ and multiply by $\lambda$ for the fraction above.

The search first measured spare angular capacity near the last corner of cell (90,90). We put low-capacity squares early and used a linear program with approximate chord costs to choose the increments. We reduced the most difficult increments during exact verification. Only the integer table and the order enter the proof. The advantage of fine stages is that a point need only tolerate the extra density from stages already reached.

## What must be bounded

Use direction charts $e=(1,m),(1,-m),(m,1),(-m,1)$ for $0\le m\le1$. Measure chords in unit-square coordinates by $p+ue$, integrating in $u$. Let $f_p(e)$ be the chord integral of the unscaled density over sites up to and including the pivot's stage or clock time. Write $f^{\rm all}$ for the unrestricted total. We need strict uniform bounds

$$
\lambda f^{\rm all}(e)/b < 2,\qquad
\frac{3\lambda^2}{\pi^2}\sum_{\rm charts}\int_0^1 f_p(e)^2\,dm < 1,
$$

where the first bound concerns primitive lattice directions of maximum component magnitude $b$.

For completeness, put masses equal to scaled densities divided by $n$ at the centres of the $n^2$ grid squares. Omitting all partition boundaries loses $O(1)$ mass. On a primitive line the step in $u$ is $b/n$. The earlier mass is at most $\lambda f_p/b+O(1/n)$ by interval counting, uniformly because the finite partition and clock cuts have bounded complexity. The full line estimate is identical. Unordered pair mass is at most half the squared earlier mass. There are $O(b)$ primitive directions at height $b$, and summing all error terms up to $n$ costs $O(1)$. For $g(m)=f_p(e)^2$ use

$$
\sum_{b\le n} b^{-2}\!\!\sum_{0<a<b,\ (a,b)=1}g(a/b)
=\frac6{\pi^2}\log n\int_0^1g(m)\,dm+O(1).
$$

Indeed each fixed $u$ traces a segment as $m$ varies, giving uniformly bounded variation through the finite partition and clock half-planes. Integration in $u$ and squaring preserve a uniform bound. Apply the bounded-variation mesh estimate at each denominator after Möbius inversion of coprimality. The mesh errors sum absolutely, and the main coefficient is $\sum_{d\ge1}\mu(d)/d^2=6/\pi^2$. Axes and diagonals contribute $O(1)$. Thus the earlier pair mass is bounded by a fixed coefficient less than one times $\log n$, plus $O(1)$. The masses are $O(1/n)$. Taking a sufficiently small fixed margin gives both hypotheses of Theorem 2, yielding the total mass minus $o(n)$.

### Full lines

[check.py](check.py) checks heights 1 through 4 at integer intercepts $c$ of $by=ax+c$ in cell units. For nonzero slope the base integral is piecewise linear in $c$, breaking only at cell corners. The midpoint sum in steps $1/|a|$ is exact at these intercepts. For axes use the largest row sum. Symmetry covers steep lines. The maximum cell height bounds all $b\ge5$.

Every changed square lies in $[90.5,91]^2$. The base integral divided by $b$ is below $8/5$ for $b\ge2$ and for axes or diagonals through this region. For diagonals the bounding intercepts are $-1,0,1$ or $181,182$. The patch adds at most $4/(2\cdot96)$ in any chart. Scaling the sum leaves room below 2. Unaffected height-one lines pass directly.

### Earlier pairs

For pivots outside the new stages, removing the delayed squares can only decrease earlier mass. We use the inherited estimate $0.303964\sum\int f_p^2<1$ for the original clock. This factor exceeds $3\lambda^2/\pi^2$ using $\pi>3.14159265$.

For a pivot in stage $k$, include the full base everywhere plus increments up through $k$, even inside the pivot square. All these fields are symmetric. [envelope.cpp](envelope.cpp) checks one square of each reflected pair. The following explains the integer upper bound.

1. Use coordinates in units of $1/2048$ cell and integer heights. For positive slope, a rectangle contributes a signed sum of hinges $(x-X+(Y-y)/m)_+$ at its four corners $(x,y)$ for pivot $(X,Y)$. The signs are negative at lower left and upper right, positive at the other two. This follows by intersecting the horizontal and vertical parameter intervals of the line with the rectangle. Divide the sum by $96\cdot2048\cdot10^5$. Reflecting the vertical coordinate reverses the corner signs. Interchanging axes gives the remaining charts.
2. Combine equal corners. For each negative coefficient replace the hinge by its supporting affine function at the centre of a pivot box, choosing zero or its linear branch. This majorizes the total chord everywhere in the box. The positive hinges stay convex. The result is nonnegative since it dominates a nonnegative chord. Its square is convex, hence so is the sum of its integrals. The maximum is bounded by the largest of the four vertex values.
3. At a vertex, sort all branch changes as rational slopes. Each interval has form $a+b/m$ before division. Simultaneous changes leave no interval between them. The initial interval must have $b=0$, which the program checks. Branch values at isolated breakpoints do not matter.
4. On $[l,r]$ with $l>0$, bound the square by its endpoint secant in $1/m$. The weight on the left endpoint is $(1/m-1/r)/(1/l-1/r)$. Its mean is between $l/(l+r)$ and $1/2$ by convexity of $1/m$ and the trapezoid bound. Use whichever endpoint of that weight interval gives the larger result, then multiply by $r-l$. All rounding is upward. No logarithms or floating-point decisions are needed.
5. Where a box does not pass, subdivide into four and require all four to pass. The program fails at the resolution limit if any box remains unresolved.

The exact replay visits 4,617 boxes with minimum certified margin at least $3883/10^{12}$. Signed overflow traps are enabled. As a size check, the sum $S$ of absolute combined corner coefficients never exceeds 128,324,756. Let $R=91\cdot2048$. The constant term satisfies $|a|\le RS$. Each event up to slope $m$ has $|Y-y|\le2Rm$ since the box centre lies at least a half-box from any corner ordinate. Each change to $b$ has sign opposite the coefficient or is zero. Positive and negative coefficient sums balance, so $|b|\le RmS$. Even the endpoint-weight numerator is bounded by $2R^2((2RS)^2+1)$ before ceiling division, below the signed 128-bit limit.

## Reproduce

Run from this directory with Python 3 and a C++17 compiler supporting signed 128-bit integers and overflow traps.

~~~sh
python3 -I check.py --late
~~~

For the **inherited** angular hypothesis, a direct alternative to combining the two source receipts is to run the original Als2026 full checker on this exact base table. Use fast.cpp from the [Als2026 source linked by the constants project](https://teorth.github.io/optimizationproblems/constants/98a.html), revision 6f3ba42d80ff699ed89c235f805bc44698fad0d1, SHA-256 ba5ad358ecf7fd9889237fdc796942e44f50e3b7db8a48a11134dd9576f9310b.

~~~sh
c++ -O3 -std=c++17 -pthread -ftrapv fast.cpp -o early
./early base.dat 8 16 2560 512
~~~

This much longer run must end with no triangles left if used in place of the inherited angular estimate. The two verifiers address different sets of pivots.
