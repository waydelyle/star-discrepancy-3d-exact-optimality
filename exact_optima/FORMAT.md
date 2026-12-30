# SD3P version 1

The compressed representation is a single gzip member with no trailing bytes. Hashes in the replay logs cover the decoded bytes, including the header. File hashes in the manifest cover the stored bytes. Raw streams are also accepted. The header uses little-endian format `<4sBBQQBB`, without padding.

| Offset | Bytes | Field |
|---|---:|---|
| 0 | 4 | ASCII SD3P |
| 4 | 1 | Version 1 |
| 5 | 1 | N, 1 through 14 |
| 6 | 8 | Unsigned numerator |
| 14 | 8 | Unsigned denominator |
| 22 | 1 | Strict comparison flag, 0 or 1 |
| 23 | 1 | Axis permutation permission, 0 or 1 |

The threshold is the reduced positive fraction T = numerator/denominator in discrepancy units, below 1. Use denominators up to 10^16. The command line supplies an independent expected target, N and flags. A mismatch rejects the proof. A strict proof gives D > T and a weak proof gives D >= T. For an algebraic result the header gives the strict rational lower endpoint. Two additional arguments give an upper endpoint and a comma-separated list of closed C and open O factors with repetition. Both verifiers recompute the sign at the two endpoints and check the stronger interval claim at every leaf. Only the externally specified product can cross within the interval.

One depth-first tree follows immediately, with exactly one root. Each node begins with one tag byte.

* 254 branches. Read the next position in descending layers, x then y then z, from rank N down to 1. Enumerate labels 0 through min(N-1, number of distinct labels already seen), skipping those already on this axis, in increasing order. Parse exactly one subtree per choice. No branching is legal at depth 3N.
* 255 discards a noncanonical prefix at a complete layer. The verifier must find a strictly smaller image by permuting axes and renaming in order of first appearance. This requires permission in the header.
* A byte k between 1 and 3N+1 specifies k dual terms. All other tags including zero are invalid. Each term is three bytes. The first is 16x+y, the second is 16s+z, the third is an unsigned weight in 1 through 255. Each rank is in 1 through N+1, with N+1 denoting the sentinel. Sense 0 means closed and 1 means open. A producer that fails to reconstruct a representable ray retries or branches. There is no truncation of weights.

For each term form the union of the top max(0,N-r+s) labels on each respective axis. Every such label must already be present. The count h is N minus the size of this union. Closed factors are h/N-T, open factors h/N+T. Require positivity. Each closed term contributes its weight to each indicated rank, each open term subtracts it. On each axis the running sums over ranks 1 through N must all be nonnegative. The weighted product of closed factors must dominate the weighted product of open factors, with strictness according to the header. Only integer products enter comparison.

If m_a ranks remain on each axis and u labels have been seen, the leaf represents the product of the three m_a factorials divided by (N-u)!. This counts all completions up to relabeling of unseen labels. The independent Python implementation uses a child recurrence for the same count. Require total coverage exactly (N!)^2 and end of input. No skip, unresolved or external reference tags exist.

## Interfaces

    ./bnb_3d N T strict sym [CPU_seconds] > raw
    ./verify_cert N T strict sym file [upper product]
    python verify_cert.py N T strict sym file [upper product]
    ./stream N T strict sym output [upper product]

A dash as input means standard input. As a stream output it means discard after replay. The stream build links the producer and the independent checker as separate translation units, connecting them only by a byte callback. Each block is processed synchronously in a single thread with SHA-256 accumulation. An optional output gzip member is created during this replay. The environment variable CPU_LIMIT caps the combined computation for a stream. An interrupted run cannot produce a successful verification record. The standalone verifier does not link the engine and can independently replay every retained certificate.
