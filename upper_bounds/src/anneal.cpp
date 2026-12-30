// 3D star discrepancy annealer, N <= 126, C++20.
// State: per-axis rank orders plus rank-indexed coordinates.
// Energy (count units): sum over the critical grid of pos(excess - cut)^4.
// Hot path: running prefix counts, vectorised, with early rejection.
// Mask128 is used for the independent popcount self-check of the final energy.
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <vector>
#include <time.h>
using namespace std;
struct Mask128 {
    uint64_t lo = 0, hi = 0;
    Mask128 operator&(const Mask128& o) const { return {lo & o.lo, hi & o.hi}; }
    Mask128 operator|(const Mask128& o) const { return {lo | o.lo, hi | o.hi}; }
    int count() const { return popcount(lo) + popcount(hi); }
    bool test(int i) const { return i < 64 ? (lo >> i) & 1 : (hi >> (i - 64)) & 1; }
    static Mask128 one(int i) { return i < 64 ? Mask128{1ull << i, 0} : Mask128{0, 1ull << (i - 64)}; }
};
constexpr int W = 128, S = W + 8;
int n, K;          // K = padded row length
float cut;
mt19937_64 rng;
double U() { return (rng() >> 11) * 0x1p-53; }
int R(int m) { return int((__uint128_t(rng()) * m) >> 64); }

struct State {
    int pt[3][S], rk[3][S];        // rank -> point, point -> rank (ranks 1..n)
    alignas(64) float x[3][S], x1[3][S];  // x[d][r], x1[d][r] = x[d][r+1]
    double slabE[3][S];
    void setx(int d, int r, float v) { x[d][r] = v; if (r) x1[d][r - 1] = v; }
    void seal() {
        for (int d = 0; d < 3; d++) {
            x[d][0] = 0; x[d][n + 1] = 1;
            for (int r = n + 2; r < S; r++) x[d][r] = 0;
            for (int r = 0; r < S - 1; r++) x1[d][r] = x[d][r + 1];
            for (int r = 1; r <= n; r++) rk[d][pt[d][r]] = r;
        }
    }
    // energy of slab i on axis d; stops when > limit; optional marginals
    template <bool MARG>
    double slab(int d, int i, double limit, double* mj = nullptr, float* mk = nullptr) const {
        const int B = d == 2 ? 0 : d + 1, C = d == 0 ? 2 : d - 1;
        alignas(64) float cnt[S];
        memset(cnt, 0, sizeof(float) * K);
        const float a0 = n * x[d][i], a1 = n * x[d][i + 1];
        const float *__restrict z0 = x[C], *__restrict z1 = x1[C];
        const int* rd = rk[d]; const int* rc = rk[C]; const int* pb = pt[B];
        double tot = 0;
        const float c = cut;
        for (int j = 0; j <= n; j++) {
            if (j) {
                int q = pb[j];
                if (rd[q] <= i) { int r = rc[q]; for (int k = r; k < K; k++) cnt[k] += 1.f; }
            }
            const float lo = a0 * x[B][j], hi = a1 * x[B][j + 1];
            float e = 0;
            if constexpr (MARG) {
#pragma clang loop vectorize(enable) interleave(enable)
                for (int k = 0; k <= n; k++) {
                    float p = cnt[k] - lo * z0[k] - c, q = hi * z1[k] - cnt[k] - c;
                    p = p > 0 ? p : 0; q = q > 0 ? q : 0; p *= p; q *= q;
                    float f = p * p + q * q; mk[k] += f; e += f;
                }
                mj[j] += e;
            } else {
#pragma clang fp reassociate(on) contract(fast)
#pragma clang loop vectorize(enable) interleave(enable)
                for (int k = 0; k <= n; k++) {
                    float p = cnt[k] - lo * z0[k] - c, q = hi * z1[k] - cnt[k] - c;
                    p = p > 0 ? p : 0; q = q > 0 ? q : 0; p *= p; q *= q;
                    e += p * p + q * q;
                }
            }
            tot += e;
            if (!MARG && tot > limit) return tot;
        }
        return tot;
    }
    double range(int d, int l, int r, double limit) const {
        double e = 0;
        for (int i = l; i <= r; i++) { e += slab<false>(d, i, limit - e); if (e > limit) break; }
        return e;
    }
    double total() {
        double t = 0;
        for (int d = 0; d < 3; d++) { double s = 0; for (int i = 0; i <= n; i++) s += slabE[d][i] = slab<false>(d, i, 1e300); t = s; }
        return t;
    }
    double selfcheck() const {   // popcount evaluation, independent of slab()
        vector<Mask128> m[3];
        for (int d = 0; d < 3; d++) { m[d].resize(n + 1); for (int r = 1; r <= n; r++) m[d][r] = m[d][r - 1] | Mask128::one(pt[d][r]); }
        double e = 0;
        for (int i = 0; i <= n; i++) for (int j = 0; j <= n; j++) { auto s = m[0][i] & m[1][j];
            for (int k = 0; k <= n; k++) { int h = (s & m[2][k]).count();
                double p = max(0., h - double(n) * x[0][i] * x[1][j] * x[2][k] - cut), q = max(0., double(n) * x[0][i + 1] * x[1][j + 1] * x[2][k + 1] - h - cut);
                e += p * p * p * p + q * q * q * q; } }
        return e;
    }
    struct Box { float ex; int r[3]; bool closed; };
    void worst(vector<Box>& out, size_t cap) const {
        out.clear();
        alignas(64) float cnt[S];
        for (int i = 0; i <= n; i++) {
            memset(cnt, 0, sizeof cnt);
            for (int j = 0; j <= n; j++) {
                if (j) { int q = pt[1][j]; if (rk[0][q] <= i) for (int k = rk[2][q]; k <= n; k++) cnt[k] += 1; }
                float lo = n * x[0][i] * x[1][j], hi = n * x[0][i + 1] * x[1][j + 1];
                for (int k = 0; k <= n; k++) {
                    float p = cnt[k] - lo * x[2][k], q = hi * x[2][k + 1] - cnt[k];
                    if (p > cut) out.push_back({p, {i, j, k}, true});
                    if (q > cut) out.push_back({q, {i, j, k}, false});
                }
            }
        }
        size_t c = min(cap, out.size());
        partial_sort(out.begin(), out.begin() + c, out.end(), [](auto& a, auto& b) { return a.ex > b.ex; });
        out.resize(c);
    }
    double disc() const { vector<Box> b; float s = cut; cut = 0; worst(b, 1); cut = s; return b.empty() ? 0 : b[0].ex; }
};
const char* OPN[] = {"shift", "adj_swap", "near_swap", "far_swap", "cycle3", "block", "dual_axis", "crit_box"};
long tried[8], acc[8]; double drift = 0;

struct Annealer {
    State s, best; double E, bestE;
    vector<State::Box> crit;
    // apply: replace pt[d][l..r] order with buffer; returns nothing
    void setpt(int d, int r, int p) { s.pt[d][r] = p; s.rk[d][p] = r; }
    void swp(int d, int i, int j) { int a = s.pt[d][i], b = s.pt[d][j]; setpt(d, i, b); setpt(d, j, a); }
    void commit(int d, int l, int r, auto undo, auto redo) {
        // update cached marginals of the other two axes
        static double mj0[S], mj1[S]; static float mk0[S], mk1[S];
        memset(mj0, 0, sizeof mj0); memset(mj1, 0, sizeof mj1); memset(mk0, 0, sizeof mk0); memset(mk1, 0, sizeof mk1);
        for (int i = l; i <= r; i++) s.slabE[d][i] = s.slab<true>(d, i, 0, mj1, mk1);
        undo(); for (int i = l; i <= r; i++) s.slab<true>(d, i, 0, mj0, mk0); redo();
        int B = (d + 1) % 3, C = (d + 2) % 3;
        for (int j = 0; j <= n; j++) { s.slabE[B][j] += mj1[j] - mj0[j]; s.slabE[C][j] += double(mk1[j]) - mk0[j]; }
    }
    bool attempt(int d, int l, int r, double T, auto redo, auto undo) {
        double old = 0; for (int i = l; i <= r; i++) old += s.slabE[d][i];
        double lim = old - T * log(U() + 1e-300);
        redo();
        double ne = s.range(d, l, r, lim);
        if (ne > lim) { undo(); return false; }
        commit(d, l, r, undo, redo); E += ne - old; return true;
    }
    bool shift(int d, int i, double w, double T) {
        float old = s.x[d][i], nx = old + float(w);
        if (nx <= s.x[d][i - 1] || nx >= s.x[d][i + 1]) return false;
        return attempt(d, i - 1, i, T, [&] { s.setx(d, i, nx); }, [&] { s.setx(d, i, old); });
    }
    bool swapmove(int d, int i, int j, double T) {
        if (i > j) swap(i, j);
        if (i < 1 || j > n || i == j) return false;
        auto f = [&] { swp(d, i, j); };
        return attempt(d, i, j - 1, T, f, f);
    }
    bool perm(int d, int l, int r, const int* np, double T) {
        int op[S]; for (int k = l; k <= r; k++) op[k - l] = s.pt[d][k];
        return attempt(d, l, r - 1, T, [&] { for (int k = l; k <= r; k++) setpt(d, k, np[k - l]); }, [&] { for (int k = l; k <= r; k++) setpt(d, k, op[k - l]); });
    }
    void run(long steps, double T0, double T1, double w0, double w1) {
        s.seal(); E = s.total(); best = s; bestE = E;
        const long refresh = n <= 50 ? 500 : 1000; bool stale = false; drift = 0;
        for (long t = 0; t < steps && bestE > 0; t++) {
            if (t % refresh == 0 || stale) {   // resynchronise energy and critical boxes often
                double E1 = s.total(); if (t) drift = max(drift, fabs(E1 - E) / (1e-3 + E1)); E = E1; s.worst(crit, 24); stale = false;
                if (E < bestE) { bestE = E; best = s; }
            }
            double f = double(t) / steps, T = T0 * pow(T1 / T0, f), w = (w0 * pow(w1 / w0, f)) / n;
            int d = R(3), i = 1 + R(n), op; double u = U(); bool ok = false;
            if (u < .50) { op = 0; ok = shift(d, i, (2 * U() - 1) * w, T); }
            else if (u < .80) { op = 1; ok = swapmove(d, i, i + 1, T); }
            else if (u < .86) { op = 2; ok = swapmove(d, i, i + 2 + R(3), T); }
            else if (u < .87) { op = 3; ok = swapmove(d, i, 1 + R(n), T); }
            else if (u < .90) { op = 4; int len = 3 + R(3); if (i + len - 1 <= n) { int np[8]; for (int k = 0; k < len; k++) np[k] = s.pt[d][i + k];
                    int a = 0, b = 1 + R(len - 2), c = len - 1; int tm = np[a]; if (R(2)) { np[a] = np[b]; np[b] = np[c]; np[c] = tm; } else { np[a] = np[c]; np[c] = np[b]; np[b] = tm; }
                    ok = perm(d, i, i + len - 1, np, T); } }
            else if (u < .93) { op = 5; int len = 3 + R(4); if (i + len - 1 <= n) { int np[8]; for (int k = 0; k < len; k++) np[k] = s.pt[d][i + k];
                    int sh = 1 + R(min(2, len - 1)); if (R(2)) sh = len - sh; rotate(np, np + sh, np + len); ok = perm(d, i, i + len - 1, np, T); } }
            else if (u < .96) { op = 6;  // exchange neighbours on one axis and a second near move on another
                if (i < n) { int p = s.pt[d][i], d2 = (d + 1 + R(2)) % 3, r2 = s.rk[d2][p], r3 = r2 + (R(2) ? 1 : -1);
                    if (r3 >= 1 && r3 <= n) { double E0 = E; State* sv = &save; *sv = s; double lim = E0 - T * log(U() + 1e-300);
                        swapmove(d, i, i + 1, 1e300); swapmove(d2, r2, r3, 1e300);
                        if (E > lim) { s = *sv; E = E0; } else ok = true; } } }
            else { op = 7;
                if (!crit.empty()) { auto& b = crit[R(crit.size())]; d = R(3); int r = b.r[d];
                    if (b.closed) { // too many points: expel boundary point or widen the box
                        if (r >= 1) ok = R(2) ? swapmove(d, r, r + 1 + (R(4) == 0), T) : shift(d, r, U() * w, T);
                    } else {        // too few points: admit the next point or shrink the box
                        if (r + 1 <= n) ok = R(2) ? swapmove(d, r, r + 1 + (R(4) == 0), T) : shift(d, r + 1, -U() * w, T); } } }
            tried[op]++; acc[op] += ok; if (ok && op == 3) stale = true;   // far swap: refresh at once
            if (ok && E < bestE - 1e-9 && f > .5) { bestE = E; best = s; }
        }
        E = s.total(); if (E < bestE) { bestE = E; best = s; }
        s = best; E = s.total();
    }
    State save;
};
int main(int argc, char** argv) {
    if (argc < 9) { fprintf(stderr, "engine N seed cut restarts steps T0 T1 out [initfile|-] [w0 w1]\n"); return 2; }
    n = atoi(argv[1]); if (n < 2 || n > 126) return 2;
    K = n + 1;
    rng.seed(atoll(argv[2])); cut = atof(argv[3]); int rs = atoi(argv[4]); long steps = atof(argv[5]);
    double T0 = atof(argv[6]), T1 = atof(argv[7]);
    double w0 = argc > 10 ? atof(argv[10]) : .8, w1 = argc > 11 ? atof(argv[11]) : .03;
    // init file: tag, 3n point labels by rank, 3n coordinates by rank (order is taken from the labels, never from rounded coordinates)
    struct Init { string tag; vector<int> o; vector<double> x; }; vector<Init> init;
    if (argc > 9 && strcmp(argv[9], "-")) {
        FILE* f = fopen(argv[9], "r"); if (!f) return 3; char tag[256];
        while (fscanf(f, "%255s", tag) == 1) { Init q; q.tag = tag; q.o.resize(3 * n); q.x.resize(3 * n);
            for (auto& a : q.o) if (fscanf(f, "%d", &a) != 1 || a < 0 || a >= n) return 5;
            for (auto& a : q.x) if (fscanf(f, "%lf", &a) != 1 || a < 0 || a >= 1) return 6;
            init.push_back(q); }
        fclose(f); if (init.empty()) return 7;
    }
    static Annealer A;
    for (int it = 0; it < rs; it++) {
        string tag = "random";
        if (init.empty()) for (int d = 0; d < 3; d++) { for (int r = 1; r <= n; r++) { A.s.pt[d][r] = r - 1; A.s.x[d][r] = (r - .5) / n; } shuffle(A.s.pt[d] + 1, A.s.pt[d] + n + 1, rng); }
        else { auto& q = init[it % init.size()]; tag = q.tag;
            for (int d = 0; d < 3; d++) {
                for (int r = 1; r <= n; r++) { A.s.pt[d][r] = q.o[d * n + r - 1]; A.s.x[d][r] = float(q.x[d * n + r - 1]); }
                for (int r = 1; r <= n; r++) if (A.s.x[d][r] <= (r > 1 ? A.s.x[d][r - 1] : 0.f) + 1e-6f) A.s.x[d][r] = (r > 1 ? A.s.x[d][r - 1] : 0.f) + 2e-6f;
                for (int r = n; r >= 1; r--) { float hi = r == n ? 1.f : A.s.x[d][r + 1]; if (A.s.x[d][r] >= hi) A.s.x[d][r] = hi - 2e-6f; } } }
        double c0 = double(clock()) / CLOCKS_PER_SEC;
        A.run(steps, T0, T1, w0, w1);
        double c1 = double(clock()) / CLOCKS_PER_SEC;
        double D = A.s.disc(), chk = A.s.selfcheck();
        if (fabs(chk - A.E) > 1e-3 * (1 + chk)) { fprintf(stderr, "selfcheck mismatch %g %g\n", chk, A.E); return 4; }
        FILE* o = fopen(argv[8], "a");
        if (!o) return 8;
        fprintf(o, "%.17g %.17g %s %s", D / n, A.E, tag.c_str(), argv[2]);
        for (int d = 0; d < 3; d++) for (int r = 1; r <= n; r++) fprintf(o, " %d", A.s.pt[d][r]);
        for (int d = 0; d < 3; d++) for (int r = 1; r <= n; r++) fprintf(o, " %.17g", double(A.s.x[d][r]));
        if (fputs("\n", o) < 0 || fclose(o)) return 8;
        fprintf(stderr, "N=%d it=%d tag=%s nD=%.5f D=%.6f E=%.5g cpu=%.1fs drift=%.2g\n", n, it, tag.c_str(), D, D / n, A.E, c1 - c0, drift);
    }
    for (int k = 0; k < 8; k++) fprintf(stderr, "op %s tried %ld acc %ld\n", OPN[k], tried[k], acc[k]);
}
