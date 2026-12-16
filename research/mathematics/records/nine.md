# Exactly 48 sets of squares of sizes 9 through 14

How many sets do you need to tile a rectangle, if each set contains one square of side 9, 10, 11, 12, 13 and 14?

**48 sets suffice, and fewer are impossible.** The [May 2005 Math Magic table](https://erich-friedman.github.io/mathmagic/0505.html) lists 33–48 in row 9, column 14 without a linked construction for this cell. The upper endpoint was already reported. We give an independent tiling and close the gap from below. Searches for the puzzle title, notation and side lengths on 16 December 2026 found no previous proof of this minimum.

## Why fewer cannot work

Write $k$ for the number of sets. One set has total area 811, which is prime. By [grid alignment](README.md), we can take one side to be $811j$ and the other to be $W=k/j$. Imagine an alleged solution with $k<48$. Its width must be below 48.

Each tile of side $s$ appears in exactly $s$ unit rows. Dividing the row totals by $j$ gives $811$ normalized rows with $sW$ occurrences of size $s$. This normalization is only for counting. The average number of tiles per row is

$$
\frac{(9+10+11+12+13+14)W}{811}=\frac{69W}{811}.
$$

The average is nonintegral and less than four, so rows of different lengths must occur and some row must have at most three tiles. Thus $W\le42$. No row has five tiles, since those would require width at least 45. The width ranges for one to four tiles are 9–14, 18–28, 27–42 and 36–56. Their only overlaps below 43 are 27–28 and 36–42. Neither 27 nor 28 admits a row containing an 11. Hence $36\le W\le42$ and $j=1$ since $k<48$.

Now the numbers of four-tile and three-tile rows are determined. Put

$$
F=69W-3\cdot811,\qquad T=811-F.
$$

At **width 36**, the $F=51$ four-tile rows must be four nines. Each has a nine beginning in column 9, numbering columns from zero. Conversely, if a nine starts there, the remaining widths 9 and 18 force three more nines. Each such tile contributes exactly nine rows, yet 51 is not divisible by nine.

The six remaining widths fall to counting. Write $a_s$ for the number of tiles of side $s$ on a row. Its total over all rows is $sW$.

| Width | Forced on the indicated rows | Minimum total | Available |
|---:|---|---:|---:|
| 37 | $a_9\ge3$ on each four-tile row | $3F=360$ | $9W=333$ |
| 38 | $a_9\ge2$ on each four-tile row | $2F=378$ | $9W=342$ |
| 39 | $2a_9+a_{10}\ge5$ on each four-tile row | $5F=1290$ | $28W=1092$ |
| 40 | $a_{13}+2a_{14}\ge4$ on each three-tile row | $4T=1936$ | $41W=1640$ |
| 41 | $a_{14}\ge2$ on each three-tile row | $2T=830$ | $14W=574$ |
| 42 | $a_{14}=3$ on each three-tile row | $3T=1038$ | $14W=588$ |

For 37 and 38 the four nines have only one or two spare units of width. For 39, compare four tiles to four elevens. The deficit of five requires $2a_9+a_{10}\ge5$, since larger tiles only increase the required deficit. For 40, compare three tiles to three twelves. The excess of four requires $a_{13}+2a_{14}\ge4$. For 41 and 42, compare three tiles to three fourteens. Every row of the table contradicts the supply.

## Constructing the upper bound

The [48 by 811 tiling](tiles-9-14.csv) stacks the following strips. The six tile counts on a line are **per strip**.

| Height | Copies | 9 | 10 | 11 | 12 | 13 | 14 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 12 | 9 | 0 | 0 | 0 | 4 | 0 | 0 |
| 70 | 1 | 0 | 14 | 0 | 0 | 0 | 10 |
| 73 | 1 | 8 | 0 | 10 | 5 | 2 | 3 |
| 82 | 2 | 4 | 4 | 8 | 0 | 4 | 8 |
| 121 | 1 | 4 | 3 | 14 | 1 | 14 | 5 |
| 134 | 1 | 16 | 23 | 4 | 0 | 0 | 12 |
| 141 | 1 | 12 | 0 | 4 | 6 | 24 | 2 |
| **811** | **16** | **48** | **48** | **48** | **48** | **48** | **48** |

The initial search tried whole rectangles and straight cuts, then switched to finding strips that could be combined by their six counts. A skyline search through height 150 with a cap of one million nodes per height produced 208 count vectors. An integer program selected a combination favoring many strips. Bounds of 95, 105, 115, 120 and 125 on strip height gave no combination from that pool. These failures say nothing about other ways to tile the rectangle.

The [reproduction program](generator.cpp) is a smaller deterministic search tuned after finding the witness. It fills the lowest gap in a strip, storing skyline heights and tile counts up to reflection. It drops a branch if a gap or a remaining column height cannot be written as a sum of the allowed sizes. It returns to a flat edge only at the end of a strip. It keeps one shortest representative for count vectors differing only by full rows of four twelves. It searches through height 141 and matches groups of three strips with groups of four, completing the result with rows of twelves. These parameters reproduce the construction. The lower bound above makes no assumptions about strips or cuts.

## Replication

Run from this directory. Python 3.10 or later suffices for checking both proofs numerically and both tilings cell by cell. Recreating the larger tiling also uses a C++17 compiler.

```sh
python3 check.py
mkdir -p .scratch
c++ -O3 -std=c++17 generator.cpp -o .scratch/generator
.scratch/generator > .scratch/replay.csv
cmp tiles-9-14.csv .scratch/replay.csv
```

[The checker](check.py) reads integer coordinates from the top left. It checks every one of the 38,928 cells exactly once and confirms 48 of each side. Independent of the construction, it generates possible rows at each width below 48, checks which sizes can occur, tests the average count and searches weights from 0 to 2 for the row contradictions. It checks the width-36 divisibility test separately.
