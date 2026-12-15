# A dual-vector search for the Erdős–Straus equation

**Theorem.** For every prime $n\le N$ one can decide whether $4/n$ is a sum of three positive unit fractions, and return a witness whenever it is, using

$$
O\big(N^{6/5}(\log(2N))^3\big)
$$

arithmetic operations and $O(N)$ words of space, without computing prime factorizations. Balancing the splitting point as in §7 improves the bound to $O(N^{6/5}(\log(2N))^{3/5})$. All operands have $O(\log(2N))$ bits. We count additions, comparisons, multiplications and divisions with remainder on such integers as unit operations. Extended gcd and integer square root may each cost logarithmically many operations.

This improves the exponent in the [earlier reduced-form search](../batch/note.pdf). It addresses the interval-search problem in [Theorem 3.21 and §7 of the 2026 preprint](https://arxiv.org/pdf/2608.24035v2#page=19). Restricting the output of a run to the upper half gives the same asymptotic bound on an interval. The quasi-linear question and the Erdős–Straus conjecture remain open.

## 1. What must be enumerated

For a prime $n$, at least one of the three denominators is divisible by $n$ by cross multiplication. All three cannot be multiples since division would give three positive unit fractions summing to 4. Remove one factor $n$ from each divisible denominator and divide out the common gcd $d$. Order the remaining triple $(r,s,t)$ with the exceptional denominator first, meaning the sole multiple in Type I and the sole nonmultiple in Type II. Its equation is respectively

$$
4drst=st+nrt+nrs,\qquad 4drst=nst+rt+rs.
$$

Each variable divides the product of the other two, using coprimality with $n$ where needed. For example, in Type I we cancel $n$ modulo $s,t$, and in Type II we cancel it modulo $r$. As the common gcd is one, each prime in the triple occurs in exactly two entries with the same exponent. Thus $(r,s,t)=(ub,uc,bc)$ for positive integers, with $u\le b$ after a possible swap.

In Type I we obtain $4ubcd=n(u+b)+c$. Put $f=4ucd-n>0$, so $bf=nu+c$ and $(b+u)f=(4u^2d+1)c$. As $n$ does not divide $c$, we have $\gcd(f,c)=1$. The two denominators free of $n$ contribute at least $3/n$, hence $ud\le ucd\le 2n/3$. It suffices to enumerate

$$
ef=4du^2+1,\quad 1\le e\le f,\quad ud\le N.
$$

Try either factor as $f$. Mark each $n\equiv-f\pmod{4ud}$ in $[2,N]$. Then $c=(n+f)/(4ud)$ and $b=(nu+c)/f$ are positive integers since $nu+c=(4u^2d+1)c-uf$. The denominators $(nubd,ucd,bcd)$ give a witness.

In Type II we have $4ubcd=u+b+nc$. Thus $e=(u+b)/c$ is integral, $4ubd=n+e$, and $ub\le ubd\le n/2$ since the two multiples of $n$ contribute at most $2/n$. Enumerate $u\le b$, $ub\le N$, $e\mid u+b$ by looping over $u\le\sqrt N$, $1\le c\le N/u+u$ and $2u\le ce\le N/u+u$, setting $b=ce-u$. Mark $n\equiv-e\pmod{4ub}$ with witness $(ubd,nucd,nbcd)$ where $d=(n+e)/(4ub)$. In each power-of-two box $u\asymp U$, $b\asymp V$ there are $O(UV\log(2N))$ triples by summing $O(V/c)$ over $c\le O(V)$. Marking costs $O(N/(UV))$ per triple. The whole pass costs $O(N\log^3(2N))$, including empty loops.

## 2. A second integral vector

For Type I use successive limits $L=N,\lfloor N/2\rfloor,\ldots,1$. At each limit generate pairs with $ud\le L$ but mark only those with $L/2<ud\le L$. Work first at fixed $L$ and set $\lambda=\lceil\log_2(2L)\rceil$. Choose $1\le S\le\lfloor\sqrt L\rfloor$.

Every desired tuple yields an integral positive definite matrix

$$
H=\begin{pmatrix}e&2du\\2du&df\end{pmatrix},\qquad \det H=d.
$$

Choose a shortest nonzero integral vector for $H$. It is primitive, so extend it to an integral basis of determinant one. Adjust the second vector by an integral multiple of the first to reduce their mixed entry. Inverting this basis gives $H=V^\top QV$ with

$$
Q=\begin{pmatrix}A&B\\B&C\end{pmatrix},\qquad
2|B|\le A\le C,\qquad d=AC-B^2,\qquad V=[v,w],\quad \det V=1.
$$

Here $A\le C$ follows from shortest length. In particular $3AC/4\le d\le AC$.

**The second column of $H$ is divisible by $d$.** Since $V^\top$ has an integral inverse, $Qw$ is divisible by $d$. Hence $r=Qw/d$ is integral and $w=\operatorname{adj}(Q)r$. Write $v=(x,y)^\top$ and $r=(i,j)^\top$. Both vectors are primitive because $v,w$ form a basis and a common factor of $i,j$ would divide $w$. We obtain

$$
\begin{aligned}
 e&=Ax^2+2Bxy+Cy^2,\\
 f&=Ci^2-2Bij+Aj^2,\\
 2u&=xi+yj,\\
 1&=xjA+(yj-xi)B-yiC.
\end{aligned}
$$

The last line is the determinant condition. Conversely, for any reduced $Q$ and integral vectors satisfying these equations with $u$ a positive integer, take $w=\operatorname{adj}(Q)r$. Then $V^\top QV$ has the displayed entries of $H$ and determinant $d$. Cancelling $d$ gives $ef=4du^2+1$. The determinant condition and the bounds on $e,f$ are linear in the three unknown entries of $Q$ once the vectors have been chosen.

## 3. Small determinants and axes

**Small determinants.** For $d\le S$ use the first-vector enumeration in [§§3–5 of the previous note](../batch/note.tex). Here are its details and the dependence on $S$. Enumerate $A\le\sqrt{4S/3}$, $2|B|\le A$ and $A\le C\le(S+B^2)/A$. For each form let $E_d=\lfloor\sqrt{4d\lfloor L/d\rfloor^2+1}\rfloor$. Enumerate primitive $v$ with $e=v^\top Qv\le E_d$, $\gcd(e,2d)=1$, in the box $Ax^2,Cy^2\le2E_d$. This box suffices since $e\ge(Ax^2+Cy^2)/2$. Negating both columns allows us to take the first nonzero component of $v$ positive. Extend $v$ by any $w$ with determinant one. The integer $k=v^\top Qw$ is fixed modulo $e$ since completions differ by multiples of $v$. Visit positive $u\le L/d$ with

$$
u\equiv k(2d)^{-1}\pmod e,\qquad e^2\le4du^2+1.
$$

Use the single class zero for modulus one. This includes the original $u$. Conversely $e(w^\top Qw)-k^2=d$ proves divisibility by $e$ after cancellation of $d$.

For $D/2<d\le D$ there are $O(D^{3/2})$ reduced forms by summing $O(A(1+D/A))$ over $A\ll\sqrt D$. Each box has $O(L/d)$ vectors, since $A,C\le4d/3$ and $E_d\asymp L/\sqrt d$ for $d\le\sqrt L$. Each vector visits at most $1+L/(de)$ values. The primitive axes have at most four vectors. Elsewhere $e\ge\sqrt d\,|xy|$, so $\sum_v 1/e\ll 1+\lambda^2/\sqrt d$. Summing the blocks gives $O(L\sqrt S+L\lambda^3)$ operations.

For constant-time inverse lookups use a table of residues, nonunit flags and inverses modulo every integer up to $3\lfloor\sqrt L\rfloor+3$ in $O(L\lambda)$ operations and $O(L)$ space. This covers $|x|,|y|,2d$ since $E_d\le\sqrt{4L^2+1}$. The table may be filled lazily with the same bound. If $y\ne0$, take $t=x^{-1}\bmod |y|$ and $w=((xt-1)/y,t)^\top$. For $y=0$ use $w=(0,x)^\top$ since $x=\pm1$. Given $j=e^{-1}\bmod 2d$, the inverse of $2d$ modulo $e$ is $(1-je)/(2d)\bmod e$. Square roots cost $O(\lambda)$ per form, absorbed above.

**Axes for $d>S$.** If a component of either $v$ or $r$ vanishes, primitivity makes the other component $\pm1$. Thus one of $e,f$ equals $A$ or $C$ and is at most $4d/3$. For each $1\le u\le L/(S+1)$, try odd $1\le z\le4L/(3u)$ coprime to $2u$. Visit $S<d\le L/u$ in the class

$$
d\equiv -(2u)^{-2}\pmod z .
$$

Again use zero for modulus one. Take the pair $z,(4du^2+1)/z$ in sorted order. This can visit additional valid tuples. There are $O(L\lambda)$ choices before the gcd test and at most $1+L/(uz)$ visits each. Even with extended gcd the total is $O(L\lambda^2)$.

## 4. Off-axis boxes for $d>S$

Use powers of two $a,c,E$ starting at one. Impose

$$
a\le A<2a,\qquad c\le C<2c,\qquad E\le e<2E .
$$

It suffices to take $a\le c$, $3ac\le4L$, $4ac>S$. Put

$$
M=\max(S+1,\lceil3ac/4\rceil),\qquad U=\lfloor L/M\rfloor,\qquad
H_0=\lfloor4L^2/M\rfloor+1,\qquad F=\lfloor H_0/E\rfloor .
$$

Indeed $M\le d<4ac$ gives $u\le U$ and $ef=4du^2+1\le4L^2/d+1\le H_0$. Thus $E\le\lfloor\sqrt{H_0}\rfloor$ and $f\le F$.

Enumerate primitive vectors with nonzero integer components satisfying

$$
ax^2+cy^2\le 2(2E-1),\qquad ci^2+aj^2\le 2F.
$$

The lower norm bounds for $Q$ and its adjugate justify these tests. Require $x>0$, since negating both columns preserves all equations. Start with $i>0$ and choose the sign of the whole second vector to give a positive dot product. Reject zero or odd dot products, and retain only $xi+yj=2u$ with $1\le u\le U$. For each vector pair enumerate all integer points of the determinant plane in §2 subject to the displayed intervals on $A,C,e$ and $2|B|\le A\le C$, $e\le f\le F$. Section 5 gives an elementary algorithm. Finally filter by $d>S$ and $L/2<ud\le L$.

Loop over rectangular boxes given by dropping the other summand in each vector inequality. Because all four components are nonzero, the number of candidate vector pairs per box is

$$
O\left(\sqrt{E/a}\sqrt{E/c}\sqrt{F/c}\sqrt{F/a}\right)
=O\left((L/(ac))^2\right).
$$

Skip the box before starting either vector loop if $2(2E-1)<c$ or $2F<c$. Otherwise $a\le c$ ensures that every rectangular side has at least one integer of the required sign. Thus the product bound covers all prefixes of the loops, even when gcd or norm tests eliminate every pair. Each iteration costs $O(\lambda)$ including any repeated integer roots and gcd tests. For a fixed product $ac$ there are $O(\lambda)$ choices of $a,c$ and $O(\lambda)$ choices of $E$. Summing over the powers of two $ac>S/4$ gives $O((L/S)^2\lambda^2)$ vector pairs. The overhead for the boxes alone, including integer square roots, is $O(\lambda^4)$.

## 5. Enumerating an integer plane

Write the determinant plane as $\alpha A+\beta B+\gamma C=1$, where $\alpha=xj\ne0$. Let $g=\gcd(\alpha,\beta)$. Reject if $\gcd(g,\gamma)>1$. Take $z=\gamma^{-1}\bmod g$ with $z=0$ for $g=1$. Choose $p,q$ with $p\alpha+q\beta=g$ by extended gcd. All integral solutions are parameterized exactly once by integers $t,s$ as follows.

$$
C=z+gt,\qquad h=(1-\gamma C)/g,\qquad
A=ph+(\beta/g)s,\qquad B=qh-(\alpha/g)s.
$$

This also covers $\beta=0$. The interval for $C$ bounds $t$. Substitution gives a constant number of linear inequalities. Those with zero coefficient of $s$ further restrict $t$ or reject the plane. The others supply lower and upper affine rational bounds on $s$. Both sides exist because $A,B$ are bounded and the direction in $s$ is nonzero.

Split the integer interval for $t$ at every pairwise intersection of the boundary lines, using the floor of its abscissa and the next integer as cuts. Parallel lines need no cut. This isolates integral ties and leaves a constant number of pieces. On each, one lower line $\ell(t)$ and one upper line $h(t)$ are active, with fixed order. Skip pieces where $\ell(t)>h(t)$. In each remaining column the number of integers is

$$
1+\lfloor h(t)\rfloor+\lfloor-\ell(t)\rfloor .
$$

For completeness the [Euclidean floor sum](https://atcoder.jp/contests/practice2/editorial/579) on $0\le t<n$ computes the sum of $\lfloor(at+b)/m\rfloor$ for $m>0$. First divide $a,b$ by $m$ with nonnegative remainders and add the contributions of their quotients explicitly. With $0\le a,b<m$, write $an+b=mY+R$, $0\le R<m$. If $Y=0$ the residual sum is zero. Otherwise $a>0$. For $1\le y\le Y$ there are exactly $\lfloor(an+b-my)/a\rfloor$ columns satisfying $at+b\ge my$. Summing and reversing $y$ gives the new floor sum with arguments $(Y,m,R,a)$. The moduli follow Euclid, so this takes $O(\lambda)$ operations. Translation handles any starting column.

Count a whole piece this way and discard it if empty. Bisect nonempty pieces until reaching individual columns, then emit every admissible $s$. At each of $O(\lambda)$ levels the number of visited subintervals is bounded by twice the number of output points, apart from initial counts. The total cost for a plane with $K$ points is $O(\lambda+K\lambda^2)$. The procedure uses no integer-programming oracle.

## 6. Bounding the total output before the last filter

Every point emitted in §5 already gives a valid divisor pair by the determinant identity. Even before checking the final restrictions on $d$ and $ud$ we have

$$
ud<4ac\,U\le 16L/3 .
$$

A fixed $(u,d,e,f)$ fixes $H$. It admits at most 16 reduced oriented bases. In fact for a reduced $Q$,

$$
v^\top Qv\ge A(x^2-|xy|+y^2).
$$

Thus the first basis vector is shortest, and in any fixed reduced basis at most eight nonzero vectors can be shortest. They belong to the eight nonzero pairs in $\{-1,0,1\}^2$. For a fixed first vector, oriented companions differ by integral multiples of it, so $|2B|\le A$ allows at most two. Each reduced basis determines $Q,V$ and hence $v,r$. The half-open intervals determine the box uniquely.

Consequently the total number of emitted points is at most

$$
16\sum_{ud\le 6L}\tau(4du^2+1)=O(L^{17/16}\lambda),
$$

where $\tau$ counts divisors. To see the bound directly, $\tau(n)^{32}\le Cn$ with finite $C$. At every prime $p\ge2^{32}$ we have $(a+1)^{32}\le p^a$ for all exponents $a\ge0$. At each smaller prime the maximum of $(a+1)^{32}/p^a$ is finite and their product suffices. Here $4du^2+1=O(L^2)$ and there are $O(L\lambda)$ choices of $u,d$.

## 7. Total cost

Combining all branches gives the following cost at scale $L$, before marking.

$$
O\left(L\sqrt S+L\lambda^3+(L/S)^2\lambda^3+L^{17/16}\lambda^3+\lambda^4\right).
$$

Taking $S=\lfloor L^{2/5}\rfloor$ gives the simpler $O(L^{6/5}\lambda^3)$ bound. To balance the two largest terms take

$$
S=\min\left(\lfloor\sqrt L\rfloor,\left\lceil(L^2\lambda^6)^{1/5}\right\rceil\right).
$$

Eventually the second term is smaller. This gives $O(L^{6/5}\lambda^{3/5})$ operations. Both cutoffs can be computed by integer comparisons and bisection. Each accepted visit marks $O(N/L)$ integers, since its modulus is $4ud>2L$. Summing $O(NL^{1/5}\lambda^{3/5})$ over successively halved $L$ proves the theorem, including the Type II pass and an elementary prime sieve.

All coefficients, intersection coordinates before division, and floor-sum arguments have size polynomial in $N$. The Euclidean recurrences keep polynomial size by reducing coefficients before each interchange. Every operand therefore fits $O(\log(2N))$ bits. Stream the plane points and use direct-indexed storage for the inverse table, sieve and one witness per input. The table can be released at the end of each scale. With schoolbook arithmetic the bit-operation bound is $O(N^{6/5}(\log(2N))^{13/5})$ on a random-access machine.

## 8. Reproduction

Run these commands from this directory using Python 3.10 or later.

```sh
python3 check.py --full
python3 dual.py 2048
python3 dual.py 2048 --balanced
```

[The audit](check.py) compares signed floor sums and integer plane output with direct loops, then compares sets of Type I tuples against exhaustive trial division on small inputs. [The interval solver](dual.py) uses [integer plane enumeration](lattice.py) and the [earlier small-determinant generator and witness code](../batch/batch.py). The default uses the simpler cutoff in §7. The optional flag uses the balanced cutoff. Both print the list of primes through the stated endpoint for which no witness was found. Finite tests check the implementation. The operation bound follows from the proof.
