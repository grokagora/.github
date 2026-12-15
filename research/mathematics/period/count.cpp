#include <algorithm>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

using namespace std;
using U = uint64_t;
using Wide = unsigned __int128;
using List = vector<U>;

constexpr U limit = 802241960520;
const List small = {2,  3,  5,  7,  11, 13, 17, 19, 23, 29, 31,  37,  41,  43, 47,
                    53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109};

U inverse(U x, U m) {
    int64_t a = 0, b = 1;
    U r = m;
    x %= m;
    while (x) {
        U q = r / x;
        r -= q * x;
        swap(r, x);
        a -= int64_t(q) * b;
        swap(a, b);
    }
    if (r != 1) throw runtime_error("invalid inverse");
    return a < 0 ? m - U(-a) : U(a);
}

Wide mul(Wide x, Wide y, Wide m) {
    if (m >> 64 == 0) return x * y % m;
    // At most 78-bit inputs keep both intermediate products below 120 bits.
    constexpr U base = U(1) << 40;
    return ((x * (y / base) % m) * base + x * (y % base)) % m;
}

Wide modpow(Wide x, Wide e, Wide m) {
    Wide acc = 1;
    while (e) {
        if (e & 1) acc = mul(acc, x, m);
        x = mul(x, x, m);
        e >>= 1;
    }
    return acc;
}

bool prime(Wide n) {
    if (n <= 37 || n >= (Wide(1) << 78)) throw runtime_error("primality range");
    Wide odd = n - 1;
    while (!(odd & 1)) odd /= 2;
    for (U p : small) {
        if (p > 37) break;
        Wide v = modpow(p, odd, n);
        if (v == 1) continue;
        Wide t = odd;
        while (v != n - 1) {
            t *= 2;
            if (t == n - 1) return false;
            v = mul(v, v, n);
        }
    }
    return true;
}

Wide split(Wide n) {
    for (U c = 1; c < 100; c++) {
        Wide x = 2, y = 2, d = 1;
        auto move = [&](Wide z) {
            Wide t = mul(z, z, n) + c;
            return t < n ? t : t - n;
        };
        while (d == 1) {
            Wide prod = 1;
            for (int i = 0; i < ((n < 100000000 || c > 5) ? 1 : 32); i++) {
                x = move(x);
                y = move(move(y));
                prod = mul(prod, x > y ? x - y : y - x, n);
            }
            d = n;
            while (prod) {
                d %= prod;
                swap(d, prod);
            }
        }
        if (d < n) return d;
    }
    throw runtime_error("unable to split");
}

void decompose(Wide n, vector<Wide> &fs) {
    if (prime(n)) {
        fs.push_back(n);
        return;
    }
    Wide d = split(n);
    decompose(d, fs);
    decompose(n / d, fs);
}

template <class T> vector<T> divisors(T n, int power = 1) {
    if (!n) throw runtime_error("zero divisor argument");
    vector<T> ds{1};
    auto append = [&](T p, int e) {
        size_t count = ds.size();
        T f = 1;
        for (int i = 0; i < e * power; i++) {
            f *= p;
            for (size_t j = 0; j < count; j++) ds.push_back(ds[j] * f);
        }
    };
    for (U p : small) {
        if (n == 1) break;
        int e = 0;
        while (n % p == 0) {
            n /= p;
            e++;
        }
        if (e) append(p, e);
    }
    if (n == 1) return ds;
    vector<Wide> fs;
    decompose(n, fs);
    sort(fs.begin(), fs.end());
    for (size_t i = 0, j; i < fs.size(); i = j) {
        j = i + 1;
        while (j < fs.size() && fs[j] == fs[i]) j++;
        append(fs[i], int(j - i));
    }
    return ds;
}

List roots(U value, U a) {
    List partial{0};
    U n = a;
    for (U p : small) {
        if (n == 1) break;
        if (n % p) continue;
        U m = 1;
        while (n % p == 0) {
            m *= p;
            n /= p;
        }
        List lifted;
        U project = a / m * inverse(a / m, m);
        for (U r = 1; r < m; ++r) {
            if (r * r % m != value % m) continue;
            for (U x : partial) lifted.push_back(x + r * project);
        }
        if (lifted.empty()) return {};
        partial = std::move(lifted);
    }
    if (n != 1) throw runtime_error("unhandled modulus");
    return partial;
}

List covered(U base, U d) {
    List hits;
    // Only periods m with lcm(base,m) = base*d contribute new classes.
    for (U h : divisors(base)) {
        U m = h * d;
        if (gcd(base, m) != h) continue;
        U inv = inverse(base / h, d);
        auto mark = [&](Wide negative) {
            if ((negative + 1) % h) return;
            U x = (negative % m + 1) / h;
            hits.push_back(Wide(d - x % d) * inv % d);
        };
        // (14a) reduces B/C to a divisor of (BCD)^2.
        if (m % 4 == 3) {
            for (Wide u : divisors(Wide((m + 1) / 4), 2)) mark(4 * u);
        }
        if (m % 4) continue;
        U g = m / 4;
        for (U b : divisors(g)) {
            // (14b) and (15a) pair inverse residue classes.
            if (b <= g / b) {
                for (U e : divisors(b + g / b)) {
                    if (e % 4 != 3 || gcd(e, g) != 1) continue;
                    mark(e);
                    mark(inverse(e, m));
                }
            }
            // (15c) can require more than 64 bits.
            for (Wide f : divisors(Wide(4) * b * g + 1)) mark(f);
        }
        // In (14c), (15b) and (15d) the two moduli are coprime even at prime powers.
        for (U a : divisors(g)) {
            if (a % 4 != 3) continue;
            U k = g / a;
            if (gcd(a, k) != 1) continue;
            U z = 4 * k * inverse(4 * k, a);
            for (U b : divisors(k)) {
                U c = k / b;
                mark(a + Wide(4) * b * k);
                mark(a + Wide(z) * c * inverse(b, a));
                for (U x : roots(a - 4 * k % a * b % a, a)) mark(a + Wide(z) * (a - x % a));
            }
        }
    }
    sort(hits.begin(), hits.end());
    hits.erase(unique(hits.begin(), hits.end()), hits.end());
    return hits;
}

struct Sieve {
    U base;
    map<U, List> cache;
    map<U, List> survivors;
    map<U, U> squares;
    explicit Sieve(U b) : base(b) {
        survivors[1] = {0};
        squares[1] = 1;
    }

    U extend(U m, U q, bool save, bool all, bool repeated) {
        if (q < 2 || q > 109 || Wide(base) * m * q > limit) throw runtime_error("outside verified range");
        auto const &old = survivors.at(m);
        // Use the new base-q digit as the bit index, including on repeated prime lifts.
        U local = 1;
        while (m % (local * q) == 0) local *= q;
        U inv = inverse(m / local, q);
        Wide allowed = (Wide(1) << q) - 1;
        if (!repeated) allowed ^= Wide(1) << (q - inverse(base, q));
        vector<Wide> bits(old.size(), allowed);
        for (U d : divisors(m * q)) {
            if (m % d == 0) continue;
            if (!cache.count(d)) cache.emplace(d, covered(base, d));
            auto const &hits = cache.at(d);
            if (hits.empty()) continue;
            U step = d / q;
            // Sparse long periods are cheaper to mark by visiting their occurrences.
            if (step <= 1000000 || hits.size() * (m / step) > old.size() / 4) {
                if (step > 4000000) {
                    unordered_map<U, Wide> mask;
                    mask.reserve(hits.size());
                    for (U x : hits) mask[x % step] |= Wide(1) << ((x / local) % q);
                    for (size_t i = 0; i < old.size(); ++i) {
                        auto it = mask.find(old[i] % step);
                        if (it != mask.end()) bits[i] &= ~it->second;
                    }
                } else {
                    vector<Wide> mask(step);
                    for (U x : hits) mask[x % step] |= Wide(1) << ((x / local) % q);
                    for (size_t i = 0; i < old.size(); ++i) bits[i] &= ~mask[old[i] % step];
                }
            } else {
                for (U x : hits) {
                    Wide keep = ~(Wide(1) << ((x / local) % q));
                    for (U r = x % step; r < m; r += step) {
                        auto it = lower_bound(old.begin(), old.end(), r);
                        if (it != old.end() && *it == r) bits[it - old.begin()] &= keep;
                    }
                }
            }
        }
        U sq = squares.at(m) * (repeated ? q : (q - 1) / 2);
        squares[m * q] = sq;
        // Once the support is fixed, every lift of a unit square stays square.
        U n = repeated ? sq : 0;
        for (Wide z : bits) n += __builtin_popcountll(U(z)) + __builtin_popcountll(U(z >> 64));
        if (n < sq) throw runtime_error("square obstruction failed");
        if (!save) return n;
        List &next = survivors[m * q];
        next.reserve(n - (all ? 0 : sq));
        vector<pair<U, vector<bool>>> qr;
        if (!all && !repeated) {
            for (U p : small) {
                if (p < 5 || m * q % p) continue;
                vector<bool> ok(p);
                for (U x = 1; x < p; x++) ok[x * x % p] = true;
                qr.emplace_back(p, std::move(ok));
            }
        }
        for (size_t i = 0; i < old.size(); i++) {
            U t = old[i];
            Wide z = bits[i];
            while (z) {
                U x = U(z) ? __builtin_ctzll(U(z)) : 64 + __builtin_ctzll(U(z >> 64));
                z &= z - 1;
                U r = t + m * ((x + q - (t / local) % q) * inv % q);
                bool square = !qr.empty();
                for (auto const &[p, ok] : qr)
                    if (!ok[(base * r + 1) % p]) {
                        square = false;
                        break;
                    }
                if (!square) next.push_back(r);
            }
        }
        if (next.size() != n - (all ? 0 : sq)) throw runtime_error("lift mismatch");
        sort(next.begin(), next.end());
        return n;
    }
};

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    bool dump = argc == 2 && string(argv[1]) == "--sorted";
    U base, n, k;
    while (cin >> base >> n >> k) {
        if ((base != 12 && base != 24) || n > 9 || k > 30 || !k || !n || (dump && k != 1))
            throw runtime_error("input range");
        List ps(n), ks(k);
        for (U &p : ps) cin >> p;
        for (U &p : ks) cin >> p;
        if (!cin || ps.front() < 5 || !is_sorted(ps.begin(), ps.end()) || ks.front() != 1)
            throw runtime_error("invalid prefix");
        Sieve s(base);
        U m = 1, count = 0;
        for (U q : ps) {
            bool more = q != ps.back();
            if (find(small.begin(), small.end(), q) == small.end() || m % q == 0)
                throw runtime_error("invalid prime");
            count = s.extend(m, q, more || k > 1 || dump, more || dump, false);
            m *= q;
        }
        if (dump) {
            for (U t : s.survivors.at(m)) {
                U n = base * t + 1;
                char bytes[8];
                for (int i = 0; i < 8; i++) bytes[i] = char((n >> (8 * i)) & 255);
                cout.write(bytes, 8);
            }
            continue;
        }
        for (U t : ks) {
            if (t < 1 || t > 30) throw runtime_error("invalid multiplier");
            if (t > 1) {
                U p = 2;
                while (t % p) ++p;
                if (base * m % p) throw runtime_error("unexpected new prime");
                bool save = any_of(ks.begin(), ks.end(), [&](U x) { return x > t && x % t == 0; });
                count = s.extend(m * (t / p), p, save, false, true);
            }
            cout << base * m * t << " " << count << endl;
        }
    }
}
