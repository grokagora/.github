# Why 56 copies of each square are necessary

Can you tile a rectangle with equal numbers of 6 by 6, 7 by 7 and 8 by 8 squares? How few copies of each can you use?

**The minimum is 56 of each, or 168 squares.** The [May 2005 Math Magic table](https://erich-friedman.github.io/mathmagic/0505.html) gives the range 38–56 in row 6, column 8. Its [published tiling](https://erich-friedman.github.io/mathmagic/0505/6,8.gif) already achieves 56. Our contribution is the lower bound. We found no earlier proof closing this entry in searches for balanced consecutive tilings, the table notation and these three square sizes on 16 December 2026.

The [second result](nine.md) closes another gap in the same table. Squares of sides 9 through 14 need exactly 48 copies each.

## A short proof

Suppose we used $k<56$ of each size. The area would be $149k$, since $6^2+7^2+8^2=149$. The number 149 is prime, so turn the rectangle so its height is $149j$. Its width is $W=k/j$.

Count the tiles crossing each unit row. A six appears on six rows, a seven on seven and an eight on eight. The average per row is therefore

$$
\frac{21k}{149j}=\frac{21W}{149}<\frac{W}{7}.
$$

**Odd height.** Color the columns in a repeating cycle of seven colors. Every six or eight covers an even number of cells of each color. Every seven covers seven of each. Thus all seven color totals have the same parity. At odd height, even one extra column changes the parity of that color, so the width must be a multiple of seven.

Write $W=7r$. Some row has at most $r-1$ tiles by the average. Even with eights, this forces $7r\le8(r-1)$, so $r\ge8$ and $W\ge56$.

**Even height.** Now $j\ge2$ and $W\le27$. The average cannot be an integer because 149 is prime and $0<W<149$. Some two rows therefore have different tile counts. At most four tiles fit. The width ranges for one, two, three or four tiles are 6–8, 12–16, 18–24 and 24–32. They overlap only at 24. But a row of width 24 must be three eights or four sixes. No seven fits.

Both cases rule out fewer than 56 of each size.

### Grid alignment

The grid involves no extra assumption. Even if rotations are allowed, two squares sharing a boundary segment have the same edge directions. A generic path from the outer boundary to any tile can avoid all vertices, so all squares align with the rectangle. Horizontal and vertical lines through tile interiors then reach the sides by sums of integer lengths. This gives integer coordinates for every edge.

## Build it

The [coordinate file](tiles.csv) rearranges blocks from the published construction. Measure from the top left of a 149 by 56 rectangle. The four vertical strips have widths 21, 64, 24 and 40.

* Fill the first strip with a 3 by 8 grid of sevens.
* In the second strip, stack two 64 by 20 panels and a grid of 8 by 2 eights.
* In the third strip, stack a grid of 4 by 8 sixes and one row of three eights.
* Fill the last strip with a 5 by 7 grid of eights.

Each 64 by 20 panel contains a 4 by 2 grid of sevens in each of the top-left and bottom-right corners. Place a row of six sixes in each of the two remaining corners. The central hole takes a single eight.

## The same argument for other sizes

**Theorem.** For even $m\ge2$, put $b=m+1$, $c=m+2$ and $P=m^2+b^2+c^2=3b^2+2$. If $P$ is prime then a rectangle tiled with $k$ copies of each of these three sizes has $k\ge bc$. For instance, sizes 12, 13 and 14 need at least 182 copies each because $P=509$ is prime. The bound need not be sharp for other triples.

Suppose $k<bc$. As before, write the dimensions as $W$ and $Pj$, with $W=k/j$. The average row count $3bW/P$ is below $W/b$ and is nonintegral since $0<W<P$ and $P$ is prime.

If $j$ is odd, the same parity argument with $b$ colors gives $W=br$. Some row has at most $r-1$ tiles, so $br\le c(r-1)$ and $r\ge c$, a contradiction.

If $j$ is even then $W<bc/2$. Let $t$ be the floor of the average. Some row has at most $t$ tiles and another has at least $t+1$, so

$$
m(t+1)\le W\le (m+2)t.
$$

This implies $t\ge m/2$. If $t\ge m/2+1$ then $W\ge m(m+4)/2\ge bc/2$. Hence $t=m/2$ and $W=m(m+2)/2$. At this width every row uses exactly $t$ tiles of side $c$ or $t+1$ tiles of side $m$, leaving no place for a tile of side $b$. This proves the theorem.

## Independent finite check

Run `python3 check.py` in this directory with Python 3.10 or later. [The script](check.py) regenerates the coordinates, counts tiles by size and checks every unit cell for overlap or omission. Separately it visits every unordered factor pair of $149k$ for $1\le k<56$. It tests the seven-color condition, the possible range of row counts, and whether a row can contain at least one tile of each specified size in turn.

```
168 squares cover 8344 cells exactly once
231 smaller dimension pairs excluded {'seven colors': 125, 'slice count': 105, 'missing size': 1}
288 squares cover 38928 cells exactly once
47 smaller widths excluded {'missing size': 30, 'row count': 10, 'nine-row divisibility': 1, 'weighted rows': 6}
```
