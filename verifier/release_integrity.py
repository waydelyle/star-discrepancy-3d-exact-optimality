#!/usr/bin/env python3
"""
Shared runtime validation, strict raw-byte I/O, JSON parsing, PNG verification,
atomic publishing, and release-inventory integrity checks.
"""
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import ast
import copy
import hashlib
import io
import json
import math
import os
import re
import secrets
import shutil
import stat
import struct
import sys
import tempfile
import unicodedata
import zlib

FROZEN_VERIFIER_SHA256 = (
    "61bb15f68e2cb4198527cd9481459452754eaa1dbc4a8b737e630b6d1d160dea"
)
CANONICAL_FIGURE_REL = "figures/star_discrepancy_breakthrough.png"
CANONICAL_FIGURE_SHA256 = (
    "6d8e086bf7b8321d4beae00111947d6fedbe6a670e67a1991a8f9478a68dda20"
)
ZENODO_SHA256 = (
    "2c62fd907053da18595e49a0c9672d72baac7697bbfeb13e476e0959feb951c4"
)

EXPECTED_ZENODO_TITLE = (
    "Exact Unconditional 3D Star Discrepancy Optimal Point Sets (N = 9 to 13), "
    "Proof of the d = 3 CDKP Conjecture for All N >= 8, and Exact-Rational "
    "Upper Bounds (N = 16 to 100)"
)
EXPECTED_ZENODO_DESCRIPTION = (
    "Exact unconditional global minima of the three-dimensional L-infinity "
    "star discrepancy D*_N(3) for N = 1 through 13 (advancing five steps past "
    "the previously solved barrier N = 8 of Clement, Doerr, Klamroth, and "
    "Paquete, arXiv:2311.17463), replayable branch-and-bound Farkas "
    "lower-bound certificates and deterministic streaming generator/verifiers, "
    "a proof of the unconditional d = 3 case of the CDKP conjecture "
    "D*_N(3) >= 3/(2N) for all N >= 8 with sharp threshold N = 8 and explicit "
    "N = 7 counterexample, and verified exact-rational 3D point sets for 14 "
    "selected sizes N in {8..100} with exact fixed-order Farkas certificates "
    "and bundled exact algebraic interior optimizers."
)
EXPECTED_ZENODO_KEYWORDS = [
    "star discrepancy",
    "quasi-Monte Carlo",
    "CDKP conjecture",
    "exact global optimization",
    "branch-and-bound",
    "Farkas certificates",
    "computer-assisted proof",
]
EXPECTED_ZENODO_CREATOR = {
    "name": "Lyle, Wayde",
    "affiliation": "Independent (Isle of Man)",
    "orcid": "0009-0002-3379-4540",
}

IMMUTABLE_RELEASE_SHA256 = {
    ".gitignore": "2497a4f58c350f792552b247e90b29eadfd9ddc7c34dc901d75794e3e5963747",
    ".zenodo.json": ZENODO_SHA256,
    "LICENSE": "87139eeaa93ec7b45b301588027b7eac36bbdf2a43389ce15e93724649624c5b",
    "README.md": "05de3a05eb8f9092a40ff09a3d57f8d2015df21d9f27f5af1189484b1ec9b3c3",
    "UNSHIPPED_INPUTS.json": "747d5ebe756322ad79f6b8b8dd3830cf3255ca60b197acdbdcdb89190138a30b",
    "certificates/stream_receipts.json": "7b517f7cb03639c408bb8cbc7b45974b5398b231dcbebb55be0fbd6cd43f4fab",
    "exact_optima/FORMAT.md": "14609a521b9cb1b1feec2fda766daabe82caade09d316b97c0b39852d525ac33",
    "exact_optima/REPORT.md": "611acffcd93de0b7b7cb9c38c0b7369cfe4cb4e8fd5a53ad6c00721da331982b",
    "exact_optima/bnb_3d.cpp": "be8a9b55d25e514a702e46ce948276b0c2b805de7faba0e5f78bb5848f7f9cc8",
    "exact_optima/build.sh": "a54c37e5146ee36adad8b918c0a06811a825a36ff3b283130acc784652b3a074",
    "exact_optima/controls.sh": "9b8313f0fa738c38d24d0b409de0e7d82b2b88bfe47ada2e28eb2322f1fe1ccc",
    "exact_optima/inspect13.cpp": "eca1f069b89b2cf797625a08d8187afb7cada333900a393e2c113f13f3644742",
    "exact_optima/logs/N10_plain.engine": "88917a3a7e1f26462c09eb497977179999b6f24f73bcba8dd6f44a8e0039839d",
    "exact_optima/logs/N10_plain.txt": "1bc7402e220cd7616d62cfa3ec9c9ec4aba7a5cf5a7c75607c88655ac487e94e",
    "exact_optima/logs/N10_sym.engine": "86d7ccb6fd34b57406c7b4bcad08da33f8558e31feb8d143ccd6f805333f58d1",
    "exact_optima/logs/N10_sym.txt": "c5b0bd23404aa1e3bcb42a801721a3dbf75aca8daee66555317de1bcc9a17d67",
    "exact_optima/logs/N11_plain.engine": "2e5ae5f56e777e954f4658ada14d34c539a185d4ff2410049ad7d6c0d176b8c2",
    "exact_optima/logs/N11_plain.txt": "2926d42ac5299b284cd35e3a0b5b4e57bc959bc49e661558d327094277baa01e",
    "exact_optima/logs/N11_sym.engine": "247555cabbc025fbf16c1de3d376d6f634df62eed3dfb4ce92f571014522256e",
    "exact_optima/logs/N11_sym.txt": "2d69f36476e443bc152c54c9f1cfa982eeaffad08f8c6d9219f658e8142bb1de",
    "exact_optima/logs/N12_plain.engine": "fcd83b7561fa3a001f353cc31480719e7d8dd90216c3a10e56f1dd9b19602779",
    "exact_optima/logs/N12_plain.txt": "65577a66b5e75aadc294bf3ec8ae3c56d781980634d5f7865bad778eba14a194",
    "exact_optima/logs/N12_sym.engine": "3ad9fbe17e8e51990afa51fe09988971d1797993a52e19cc7093e0a63cbf89d2",
    "exact_optima/logs/N12_sym.txt": "c5c003bc26ba7f27a455e782b1a163ca5fa70e360c067794ecfba15706dd640e",
    "exact_optima/logs/N13_0.125.engine": "49f3942fba89d8b01921e2a6ffea3b8ddbe1428949b9d9905e7268e4f3adc096",
    "exact_optima/logs/N13_0.125.txt": "18bd69980c58bb27cfdac4f191f85ab7af7a01d47cfa653d4e6248f9163d9f88",
    "exact_optima/logs/N13_0.127.engine": "e9951c3bbc101bacd21ac23dc0a90f3d94818d0851a9329179f01f8f495d3bea",
    "exact_optima/logs/N13_0.127.txt": "5935e1b281b511053a625083f5e7b780c89e0bd590755ce432e03d1c7a4963ca",
    "exact_optima/logs/N13_0.128.engine": "8cfb67e0621c6fef95406b495e8bbd458c6a71f9be120190f34315ae648d5c52",
    "exact_optima/logs/N13_0.128.txt": "92bd5a794ba251f3611d86a7a43f65821185bee9e3f0e384a09b96e78868460e",
    "exact_optima/logs/N13_0.129.engine": "7891923dc9423d73e511ba358622e60c2edec7d783f9e356ec7ef8e4f5538186",
    "exact_optima/logs/N13_0.129.txt": "b5ee759b987d90af5d46a1352d7bf2598e7d4b5611753070fada7fedd4bcaf33",
    "exact_optima/logs/N13_0.1294807121.engine": "3323518b2739c0b1c1935cafe439a969201a78c316ea57e61a3dcc8efdae8bc4",
    "exact_optima/logs/N13_0.1294807121.txt": "8f6dc95abc6a01307d847c3a3be12ee34fdc7c050dc05b5fa2bd1a73d48f3389",
    "exact_optima/logs/N13_sym.engine": "bb5c984bf7c48f7075bd63820f1995f3cc7617464aa7baa04cc6ac69b133124e",
    "exact_optima/logs/N13_sym.txt": "a7b70459b0964a62fcc59e374333b4f503d863096a095071d97cfec59ed832c6",
    "exact_optima/logs/N1_sym.engine": "8bee561b839b0066b0f92f218d644cfcef2b8fef44df23a6448dd809507e24e3",
    "exact_optima/logs/N1_sym.txt": "c8172030b1d59a083446ea1a083926d141a9e9be0fd806495952e1ee6156cdb3",
    "exact_optima/logs/N2_sym.engine": "2bec6925ad328dce8b5d4cb0174a229ae427be30f86e8be2bbb8d5f22838d845",
    "exact_optima/logs/N2_sym.txt": "72e65bbe2be9ed3a10ad7a2bebd1e32b7a51a845cfe068e1b290f148d2883030",
    "exact_optima/logs/N3_sym.engine": "c4c39dfcecb91e8e386e3a621f07127c1e95eb000194aee434cafe485b7ee0eb",
    "exact_optima/logs/N3_sym.txt": "610d98d5c4e693c383b8098a3623d14b9d705b0ac34467fe0776c73350f2e090",
    "exact_optima/logs/N4_sym.engine": "7c17426fc85372267f717ad78fd53acb6ad43eac7a24d26490a2944b2e70ebd3",
    "exact_optima/logs/N4_sym.txt": "cfd88a227f60652cb3028f8e501cadc15d704aaf6eda4293ee0ec34e6894aa94",
    "exact_optima/logs/N5_sym.engine": "37c01ac1c5e7a52fd4e1927a186b2f1ddf0781722f0e88965e0934b1a2ece72a",
    "exact_optima/logs/N5_sym.txt": "359a10ebbde4b12bc3a6df5759e3cac6d172dad7e346612a6105cf5814c99be3",
    "exact_optima/logs/N6_sym.engine": "45b5bdea13315e15f76edbf3f673917d32e075dd9d8423026889fc0f79d8027d",
    "exact_optima/logs/N6_sym.txt": "a79b57bf6bc2177050d152f5feeb0cd9b685c3a82d3eba3e6ba12857a8d39c0c",
    "exact_optima/logs/N7_sym.engine": "ead92ce3bff31145f30b8d493ff5ad858922a9194d8a18f2a9846912a898852a",
    "exact_optima/logs/N7_sym.txt": "5f36bd4d9a6fab34007fc01a8f5514420dc69e6f6bb8f772ab6f7238f3424363",
    "exact_optima/logs/N8_plain.engine": "bc71f30fccf5f41cb3ced5c15767ff6bdddcf93351d1471663c0558f0f7fd998",
    "exact_optima/logs/N8_plain.txt": "667a1b61dc36f6b55d2c83db554fd1dcbcd362818bdc073d4d0bc067d0144db1",
    "exact_optima/logs/N8_sym.engine": "53bc60eb26ba59aca6b8ec27646eb12e224f8d34dbe581fc1c3262dfb6007e37",
    "exact_optima/logs/N8_sym.txt": "9336bbefb6d49fd5f173844ce6934c5b2f7cf05f66cdfddcedc67df92269d820",
    "exact_optima/logs/N9_plain.engine": "aa9b82cbcda7155cc9d36e385689e44b6074d1fa323daf9cf7988c0e0db729ae",
    "exact_optima/logs/N9_plain.txt": "e26b4d5ffecd9015786ce0cc20bcf1d41936506f0b29276b2d0983126ef7bc0a",
    "exact_optima/logs/N9_sym.engine": "2d265ce41899c39169681ff81f2866c59efebce558d4393c19c7a2af7fe4f346",
    "exact_optima/logs/N9_sym.txt": "cb99d2569b9e170e8aa203a46de5dbd5ce6418cb76eae6074b47d69dc4e0a610",
    "exact_optima/logs/algebraic.txt": "f490d5f68eb275bbc410e3325fa1e6760e0a28af363df593ef45353240987363",
    "exact_optima/logs/inspect13.txt": "525cec9ec01be50a204750ec2bfd8f36ea4d0014effdd2f680e0d574747129ad",
    "exact_optima/logs/negative.txt": "2352619c1b3e7db267bb17090bfc3bd88f32b47548dc0d9a9ffb4b6e16624488",
    "exact_optima/logs/peel.txt": "9f5bef27e202e5ba534f15293d9d53e427bf4fca37a209e7f94d37c1f3ed5925",
    "exact_optima/logs/polished13.json": "dc4575ee1b128603c629311600235ef33f7f4ec556d13cf513f242e02f6fa020",
    "exact_optima/logs/probes13.txt": "b342689bb67602e1eddf1be2cd066408d87ba5166950c2f18cc32b02b45f0ef0",
    "exact_optima/logs/search13.log": "93d9f68eb59d97f95bf8bbc7e66a1fe7a1a176849ff869f84453a9925a53a7ac",
    "exact_optima/logs/search_budget.txt": "8ee57e478159e9df5f0bdb95f0ddffbe9dc2559a093acf475dedc894dbb7037b",
    "exact_optima/logs/ubsan.txt": "a9902f7f7f9e725995c7889806a870cee496cb16d30856fc0f1e1f1feb10f07e",
    "exact_optima/logs/upper10.json": "ec3bfabe85311497154104b90de0637775c0e55b8eaa37915521f8ee6fbb1fdd",
    "exact_optima/logs/upper11.json": "78ba934e5915e0bf63212d9285dda3ba8f02ba936f13cadd03792525e5dc449b",
    "exact_optima/logs/upper12.json": "038d51e6e709d90da87a186dc642a7932b2a3fd1f6411bdf0f8e8cb54404cca6",
    "exact_optima/logs/upper13.json": "a331d45bdf8f1ff810dc34a6ac7f49ee5b1a5e9ff4ae89aecc46e7ddf5c8b9f1",
    "exact_optima/logs/upper7.json": "459d0ec7f9a1a0581ded3a9041c5f6870121304b997993cd368e3263471933d9",
    "exact_optima/logs/upper8.json": "b554c491f45f82886b5cfc1e4613a291ae8b1a389eb6cce29bf7c496513323de",
    "exact_optima/logs/upper9.json": "863c4e2d3718d104457e88102abd6b2a604db9676fb474e6595a6158518192a4",
    "exact_optima/logs/witnesses.txt": "0207989f2aece7b99609833d5d88bf51639222bf1e07b50697c03e3ba3b5f496",
    "exact_optima/lp.hpp": "e634764bec32036bc7549e21d32679dc33409a9469294d570425b818843f2cea",
    "exact_optima/orders/N13.txt": "4f28a1358d07be2e7acdf2deeed134526832cbec8f7377c1da436d38af6e4780",
    "exact_optima/orders/controls.txt": "d3537f49bee641591bc54749ca964f0abc4f43680b39f1e8ee5f8b91db247464",
    "exact_optima/orders/polished13.txt": "180e0095341872433af312fbc75e2987c93f794fe778ca6818b8dfb154679ba4",
    "exact_optima/orders/seed13.txt": "e08e2584d05e0ce681e0df6b5592c6f183b29eba17db8df6933da78649e42d03",
    "exact_optima/polish13.cpp": "16e14d00e52be415fed565949a03bb8e8b07228dc0a241f4eb37f58e816f73b0",
    "exact_optima/primal.cpp": "819df956d7de75333d9785b4470317fa73062803ead5d59b370c8e2899a2be56",
    "exact_optima/primal.txt": "1f95ebd83d5bb11907c999cbb0f9c26d35427f2656021dacdb0f2efb5348bf5b",
    "exact_optima/proofs/N10_plain.bin.gz": "c09ee0e9fb097eed5eeacc1d73ae8821e2925a356efeb4617e015d3edb6ad533",
    "exact_optima/proofs/N10_sym.bin.gz": "f57ea8de9ebe2ac21c534d5be3c77a6a7d82ebaf30c7d99e8094d00813b6a564",
    "exact_optima/proofs/N11_plain.bin.gz": "074608a4accf995024b6c12b389efb8ee9a82b73316ddc67d1da39900529b0be",
    "exact_optima/proofs/N11_sym.bin.gz": "efd74e1143db9c6cc1f4f27841504094d02bf8d1bccabe9af97516e4cb8f1a84",
    "exact_optima/proofs/N12_sym.bin.gz": "f9f86d23b92c3d3a7ee377e941404386a8d0f39c6f8fdffa9a55909c29e9b90d",
    "exact_optima/proofs/N1_sym.bin.gz": "2015526277a3338910c61cfa1b0ba99e20f3d35ca162857ebb4b140435e9a8b4",
    "exact_optima/proofs/N2_sym.bin.gz": "bbaad29ee459354511423b4fe0b6cf190ff2205fcd0c466d9f4aaf38394a0f71",
    "exact_optima/proofs/N3_sym.bin.gz": "44426f857d66df5b9e04a6fd7180b6b294752373f700670c340dd5e03ef6b2ab",
    "exact_optima/proofs/N4_sym.bin.gz": "58e6c7096f920adb00a593bbe6ee325c79f9fdbfefbcb974cecb317beffa54d3",
    "exact_optima/proofs/N5_sym.bin.gz": "fe3bfcc3f30024c23fda44468f902ca55077ec53f5eea0825164192f35ee192e",
    "exact_optima/proofs/N6_sym.bin.gz": "7b01f1ef8410ec3c148070350f2248c347df4cc7aa42c2afa91fb869f84490b0",
    "exact_optima/proofs/N7_sym.bin.gz": "d334ed505a2df5c7897e2d7e616f86aa2239f741fbdf31307b0cbb89926a0ab2",
    "exact_optima/proofs/N8_plain.bin.gz": "b20c8a48323b560bc999818f0d0e73f40ddde10c9154fa222d65d724e199d7c8",
    "exact_optima/proofs/N8_sym.bin.gz": "723b0a029f1b605779421da2d0394fdc757c579d58cafbfa9e0d5667f45d9130",
    "exact_optima/proofs/N9_plain.bin.gz": "3717984048ddf0c9902cc0fb95ad333e5985489efd84f15e74ddad0729b348da",
    "exact_optima/proofs/N9_sym.bin.gz": "098e182bb92453c6e259e4d58cf8bc58c1f8cb29688741acb1c0cb60f9a2c3ee",
    "exact_optima/proofs/peel_8.json": "7c79c3c8f958f34b8cef7b25865d0f56f423bec552feeea800a200df0532e45a",
    "exact_optima/proofs/peel_9.json": "3c74958d7f74c65c956f7008a755129f7453a82b26f29adc485d6065daedd685",
    "exact_optima/search.cpp": "c1afe8bb5a4a637fe10e1015781c22ca81bcca948c0ca14c7a9ab703b4c6b44d",
    "exact_optima/theorem3_bundle.md": "78a45692c544924915bd7db63f63d16d28d7b2438665060c32a34ffde025e872",
    "exact_optima/verify_all.sh": "3437ce98698fff51fe5cd2e412e6a25417b30026621b7231eb789df1a4ce59ed",
    "exact_optima/verify_cert.cpp": "cffd5bf14a0c061b420c8354e142642f352120626ace20be6de515d3811f7856",
    "exact_optima/witnesses/N008.txt": "3743bbe05b1d083f7170fa69c811336acd4b1e14e13c3cb011a6c15d2cba9d69",
    "exact_optima/witnesses/N009.txt": "b70f76dda6e6fdd57f757e9efa4efcd3aa0bd0014157b9e7f84cb17f8032b111",
    "exact_optima/witnesses/N010.txt": "36cdd8440b531fa03692f79d38f1122579e4e405a3ca522c82f50ad0ce3d6d79",
    "exact_optima/witnesses/N011.txt": "54ea15706db3b84027929698933ce91c7910ebbfa90ede4febb044469ef68672",
    "exact_optima/witnesses/N012.txt": "1dd831cef1f19354607cc75eda8a736c99e65cc1a8f2741fd8ca38bdf77a625e",
    "exact_optima/witnesses/N013.txt": "c92933639afb0e2d5c2cccf9495c598857e28494911e550366941db19c6f6294",
    "exact_optima/witnesses/counter7.txt": "22c387edfa3003bd99496fea9d3b4b68f8956c24ebe24265405ef2d8a20601e3",
    "figures/star_discrepancy_breakthrough.png": CANONICAL_FIGURE_SHA256,
    "paper/MANUSCRIPT.md": "09f9a88d7a95ac0d442ed9ec6128df352261e1713c9467314a7b5c3067fed4fb",
    "paper/theorem3_proof.md": "9ac45557b9995845a998f065d9f18d1141dca67ec218feaa75bfdcbc09e42e14",
    "upper_bounds/REPORT.md": "c2f3931d03979e5b01dbd9d0148a9ed16cff790b99f45640b16533bc9913cf3d",
    "upper_bounds/population.json": "2b54e819bb262a2599a70bee5420dbd232bda1ea1553c4f710d3b18d9d4f4e71",
    "upper_bounds/reproduce.sh": "114261d037383bd265de7e646f1341d06e096dbfe4e7ee6567c74b8b9c058b85",
    "upper_bounds/runs/basins.log": "a94be5613b1c98768c1c0e73aa859402cc23d56fdffb404c8ffa3d42ac0d6e05",
    "upper_bounds/runs/check_fixed_order.log": "82f64397528e09b1bd4464af90fd6ac431966dd502ef27b9bd307195363c0c47",
    "upper_bounds/runs/check_fixed_order_controls.log": "5db8ea8c5f400da80b44719b3b1208de1885fdfbe6fafb34392ae49803ad8e36",
    "upper_bounds/runs/check_lineage.log": "70bd358eaa3f53db0291c0a12efa6cedb5d36c8c48bbfadd703644091d43cc2e",
    "upper_bounds/runs/check_lineage_controls.log": "acd7046cde6fbc1208c373d0b2e06cc34f9e1a83d7b1465ac154cb88368950c0",
    "upper_bounds/runs/drive.log": "8c05b09684796be6525669577aaebf7d0175c6ee8aa819ae8bbc31f5bf9dea0b",
    "upper_bounds/runs/finalize.log": "dce37648fd8fba9eba34cf3ebb16cd38a409f81e0923a0f6b1b5f856c44983c6",
    "upper_bounds/runs/ledger.jsonl": "a7f00eacbb0ab850475db68111a64019adf42ce876d0593052106236cb0c2264",
    "upper_bounds/runs/plan.log": "27cedab83d5e484d51d479fdb0a0719efa1d4c3a93df032100b805c08531250e",
    "upper_bounds/runs/smoke.log": "70a72a30b22cafbff8d2757ca05ca7e0341fe0996db7b057ef05c2e48e7c2dd9",
    "upper_bounds/runs/tables.md": "0b6df0521ef19da98f0730e79553ded25bd7edf9e2e0cc888d9b9998aa19c422",
    "upper_bounds/src/anneal.cpp": "0012f7305402f38c81f0e3e5328f9276564b32e8e7603979e433841d78b38f9d",
    "upper_bounds/src/ordls.cpp": "dedcd35009eefe9cada12de89cb949a87a258f5bf649f828320739adc0b9d26d",
    "upper_bounds/witnesses/N008.json": "7ef60701c64077ab6b99c4458fe5de198ba53fa1fd78e826cc29aeadfe8c4c70",
    "upper_bounds/witnesses/N009.json": "03fa5f9b2bc6a82074743a3e40b09c00649c6fee166c220322bb0b0a6111f9bd",
    "upper_bounds/witnesses/N010.json": "f45194d896c2dcc4e409d23a2ea877bc39b1e0ec6eee9eba3d4055e570d498fc",
    "upper_bounds/witnesses/N011.txt": "43b66177ea3fae58498bf71062f8a3dd4a43e3c227876053df701cafc2250832",
    "upper_bounds/witnesses/N012.txt": "92b361009a99f18d2bd2dd4ddd9894f2eb2c55ac74e9d8ae4aa28feafa843ba0",
    "upper_bounds/witnesses/N013.txt": "b94f9c6578ad2c7c1f673cef8cda06c78cf45b4e440b31ca4000797c47c1f7b2",
    "upper_bounds/witnesses/N016.txt": "25571f337a73f8b26d0e3c6f5f65b16f33d0f49566ec3a64060eeb7ffddea322",
    "upper_bounds/witnesses/N020.txt": "0c254b562ee5855dce40bd44352bd28e7fcadde8726caad2aed45c0424fa954a",
    "upper_bounds/witnesses/N025.json": "6bb4f79319592685a3ce5e8e8829d9286937576ff1f560f77367939135552776",
    "upper_bounds/witnesses/N032.txt": "417180e841dd4238a0aefee6a8fe9597e8054a7ab770e7b0292bbfb8284a9b50",
    "upper_bounds/witnesses/N040.txt": "e24da58cbbfb1b7b00374426f7f243e255ca279b51fea8678acd7dcc74c2ae26",
    "upper_bounds/witnesses/N050.txt": "bca9a7ae393f5dc9468d4d08c2673746c5d1ec9be9bd1b3cae64db1c9e674b56",
    "upper_bounds/witnesses/N064.txt": "46f5120041d49d505969465c5f744667dea4b4bfbaeb7985ba9f050350c31f86",
    "upper_bounds/witnesses/N100.txt": "800a1f67a77b770896148d0cfbfd526c4687e256434dbf6b093b97412e4727fb",
    "upper_bounds/witnesses/algebraic_optimizers/interior_100.json": "cc837a41bd8b5eefaa43e090db80db9cc0889b4d0e7a2bf59af2a2b085728629",
    "upper_bounds/witnesses/algebraic_optimizers/interior_11.json": "3e3ab1fc1869226a0368fbc5360fa60968cbaf76f0ca908feb2e45dfa44c60e9",
    "upper_bounds/witnesses/algebraic_optimizers/interior_12.json": "37fc706dc5bd3107b02f7b5dedeeb2ad972a3692631333e60f507059b6dff876",
    "upper_bounds/witnesses/algebraic_optimizers/interior_13.json": "d301b9beb6b9c17685a33d77df8b18da6c01faf9beab29a3a02a458370b98050",
    "upper_bounds/witnesses/algebraic_optimizers/interior_16.json": "7d7d123783380666e866720427fca234a8ec0fd192bad472cc4fde86175283c6",
    "upper_bounds/witnesses/algebraic_optimizers/interior_20.json": "e31d549981a2401472ed7441063e130e59ebedbd9b9b639af1623c0f766805c2",
    "upper_bounds/witnesses/algebraic_optimizers/interior_32.json": "3bc0fe64fea04b33288d59891b9cec76f190d5e9277806ba4601548e46be67c6",
    "upper_bounds/witnesses/algebraic_optimizers/interior_40.json": "ac3c3a196cabd80171764947a96d0744ca8fa643c78e9d079103505554ab690e",
    "upper_bounds/witnesses/algebraic_optimizers/interior_50.json": "babf7a18953d3c30e114dba668ac9e8106c847d8ee1b14e9de6f168a50bd47c3",
    "upper_bounds/witnesses/algebraic_optimizers/interior_64.json": "f4e068dc963ec188c91de22882a7536306c7666a51bf3604f8e47d085e25f061",
    "upper_bounds/witnesses/fixed_order_certificates.json": "aecb580e3191e7eb9741c4a4a0829bd2d704002f739aacfb764fd7c743cc2302",
    "upper_bounds/witnesses/verification_log.json": "9168e6c713ec5b5e7db9beabbdc5d9d34447ec9cb16c1d380475a8dd017560eb",
    "verifier/verify_discrepancy.py": FROZEN_VERIFIER_SHA256,
}

EDITABLE_RELEASE_PY = frozenset({
    "exact_optima/algebraic.py",
    "exact_optima/check_witnesses.py",
    "exact_optima/probe13.py",
    "exact_optima/produce.py",
    "exact_optima/replay_all.py",
    "exact_optima/targets.py",
    "exact_optima/test_negative_controls.py",
    "exact_optima/verify_cert.py",
    "exact_optima/verify_peel.py",
    "upper_bounds/check_fixed_order.py",
    "upper_bounds/check_lineage.py",
    "upper_bounds/src/algebraic.py",
    "upper_bounds/src/basins.py",
    "upper_bounds/src/common.py",
    "upper_bounds/src/drive.py",
    "upper_bounds/src/figure.py",
    "upper_bounds/src/finalize.py",
    "upper_bounds/src/fixed_order.py",
    "upper_bounds/src/plan.py",
    "upper_bounds/src/tables.py",
    "upper_bounds/witnesses/algebraic_optimizers/verify_algebraic_optimizers.py",
    "verifier/release_integrity.py",
    "verifier/run_controls.py",
    "verifier/verify_bnb_certificate.py",
})

EXPECTED_RELEASE_FILES = frozenset(IMMUTABLE_RELEASE_SHA256.keys()) | EDITABLE_RELEASE_PY

NO_TRAILING_LF_JSON = frozenset({
    "exact_optima/proofs/peel_8.json",
    "exact_optima/proofs/peel_9.json",
    "upper_bounds/population.json",
    "upper_bounds/witnesses/N008.json",
    "upper_bounds/witnesses/N009.json",
    "upper_bounds/witnesses/N010.json",
    "upper_bounds/witnesses/N025.json",
    "upper_bounds/witnesses/fixed_order_certificates.json",
})

_FORBIDDEN_TEXT_CHARS = frozenset({
    "\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029",
})
_ORCID_RE = re.compile(r"\A[0-9]{4}-[0-9]{4}-[0-9]{4}-[0-9]{3}[0-9X]\Z")
_SHA256_LINE_RE = re.compile(r"\A([0-9a-f]{64})  ([^\x00\r\n]+)\Z")
_HEX_SHA_RE = re.compile(r"\A([0-9a-f]{40}|[0-9a-f]{64})\Z")
_PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
_PNG_ALLOWED_BIT_DEPTHS = {
    0: frozenset({1, 2, 4, 8, 16}),
    2: frozenset({8, 16}),
    3: frozenset({1, 2, 4, 8}),
    4: frozenset({8, 16}),
    6: frozenset({8, 16}),
}
_PNG_SAMPLES_PER_PIXEL = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
_PNG_CRITICAL_CHUNKS = frozenset({b"IHDR", b"PLTE", b"IDAT", b"IEND"})
_ADAM7_PASSES = (
    (0, 0, 8, 8),
    (4, 0, 8, 8),
    (0, 4, 4, 8),
    (2, 0, 4, 4),
    (0, 2, 2, 4),
    (1, 0, 2, 2),
    (0, 1, 1, 2),
)


def require(cond, msg):
    if not cond:
        raise ValueError(msg)


def is_exact_int(value):
    return type(value) is int


def require_int(value, label, *, min_value=None, max_value=None):
    require(type(value) is int, f"{label}: expected exact int, got {type(value).__name__}")
    if min_value is not None:
        require(value >= min_value, f"{label}: {value} < {min_value}")
    if max_value is not None:
        require(value <= max_value, f"{label}: {value} > {max_value}")
    return value


def python_subprocess_flags():
    flags = ["-B"]
    if sys.flags.optimize >= 2:
        flags.append("-OO")
    elif sys.flags.optimize == 1:
        flags.append("-O")
    return flags


def _check_no_nul_or_surrogates(text, label):
    require("\x00" not in text, f"{label}: NUL character rejected")
    for ch in text:
        code = ord(ch)
        require(not (0xD800 <= code <= 0xDFFF), f"{label}: unpaired UTF-16 surrogate rejected")


def _macos_os_prefix_target(comp):
    if sys.platform != "darwin" or comp not in ("tmp", "var", "etc"):
        return None
    link_path = "/" + comp
    try:
        st = os.lstat(link_path)
    except OSError:
        return None
    if not stat.S_ISLNK(st.st_mode):
        return None
    target = os.readlink(link_path)
    if target in (f"private/{comp}", f"/private/{comp}"):
        return f"/private/{comp}"
    return None


def _validate_existing_base_dir(base_dir):
    require(isinstance(base_dir, str) and len(base_dir) > 0, "Base directory must be non-empty string")
    _check_no_nul_or_surrogates(base_dir, "base_dir")
    require(base_dir.startswith("/"), f"Base directory must be absolute: {base_dir!r}")
    parts = [p for p in base_dir.split("/") if p != ""]
    cur = "/"
    start = 0
    if parts:
        mapped = _macos_os_prefix_target(parts[0])
        if mapped is not None:
            cur = mapped
            start = 1
    for comp in parts[start:]:
        require(comp not in (".", ".."), f"Non-normalized base directory: {base_dir!r}")
        nxt = os.path.join(cur, comp)
        st = os.lstat(nxt)
        require(not stat.S_ISLNK(st.st_mode), f"Symlink component rejected in base path: {nxt!r}")
        require(stat.S_ISDIR(st.st_mode), f"Non-directory component in base path: {nxt!r}")
        cur = nxt
    return cur


def resolve_safe_path(raw_path, *, base_dir=None, allow_nonexistent_tail=False):
    """
    Walk original POSIX path components BEFORE any lexical abspath/normpath collapsing
    so symlink/../real is rejected at symlink. Allows only macOS /tmp, /var, /etc
    leading OS prefixes.
    Returns (resolved_path, existing_ancestor, missing_tail_components).
    """
    path_str = os.fspath(raw_path)
    require(isinstance(path_str, str) and len(path_str) > 0, "Path must be a non-empty string")
    _check_no_nul_or_surrogates(path_str, "path")

    if path_str.startswith("/"):
        parts = [p for p in path_str.split("/") if p != ""]
        cur = "/"
        idx = 0
        if parts:
            mapped = _macos_os_prefix_target(parts[0])
            if mapped is not None:
                cur = mapped
                idx = 1
        rem_parts = parts[idx:]
    else:
        cur = _validate_existing_base_dir(os.getcwd() if base_dir is None else os.fspath(base_dir))
        rem_parts = [p for p in path_str.split("/") if p != ""]

    for i, comp in enumerate(rem_parts):
        if comp == ".":
            st_cur = os.lstat(cur)
            require(
                not stat.S_ISLNK(st_cur.st_mode) and stat.S_ISDIR(st_cur.st_mode),
                f"Cannot traverse '.' from non-directory: {cur!r}",
            )
            continue
        if comp == "..":
            st_cur = os.lstat(cur)
            require(
                not stat.S_ISLNK(st_cur.st_mode) and stat.S_ISDIR(st_cur.st_mode),
                f"Cannot traverse '..' from non-directory: {cur!r}",
            )
            cur = os.path.dirname(cur)
            continue
        nxt = os.path.join(cur, comp)
        try:
            st = os.lstat(nxt)
        except FileNotFoundError:
            require(
                allow_nonexistent_tail,
                f"Path does not exist: {path_str!r} (missing {nxt!r})",
            )
            tail = []
            for tail_comp in rem_parts[i:]:
                require(
                    tail_comp not in ("", ".", ".."),
                    f"Traversal component {tail_comp!r} after missing path in {path_str!r}",
                )
                tail.append(tail_comp)
            return os.path.join(cur, *tail), cur, tail
        require(not stat.S_ISLNK(st.st_mode), f"Symlink component rejected: {nxt!r}")
        cur = nxt

    return cur, cur, []


def resolve_repo_root(raw_root=None):
    if raw_root is None:
        raw_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    resolved, _, missing = resolve_safe_path(raw_root, allow_nonexistent_tail=False)
    require(not missing, f"Repository root does not exist: {raw_root!r}")
    st = os.lstat(resolved)
    require(stat.S_ISDIR(st.st_mode), f"Repository root is not a directory: {resolved!r}")
    return resolved


def _norm_case_nfc(path_str):
    return unicodedata.normalize("NFC", path_str).lower()


def paths_alias(path_a, path_b):
    if _norm_case_nfc(path_a) == _norm_case_nfc(path_b):
        return True
    try:
        return os.path.samefile(path_a, path_b)
    except OSError:
        return False


def is_path_within_dir(target_path, dir_path):
    d_low = _norm_case_nfc(dir_path.rstrip("/"))
    t_low = _norm_case_nfc(target_path.rstrip("/"))
    if t_low == d_low or t_low.startswith(d_low + "/"):
        return True
    cur = target_path
    while True:
        try:
            if os.path.samefile(cur, dir_path):
                return True
        except OSError:
            pass
        parent = os.path.dirname(cur)
        if parent == cur:
            return False
        cur = parent


def _validate_rel_path(rel_path):
    require(isinstance(rel_path, str) and len(rel_path) > 0, "Relative path must be non-empty")
    _check_no_nul_or_surrogates(rel_path, "rel_path")
    require(not rel_path.startswith("/"), f"Absolute path not allowed as relative path: {rel_path!r}")
    require("\\" not in rel_path, f"Backslash not allowed in POSIX relative path: {rel_path!r}")
    parts = rel_path.split("/")
    for part in parts:
        require(part not in ("", ".", ".."), f"Unsafe relative path component in {rel_path!r}")
    return rel_path


def read_regular_bytes(path, *, base_dir=None):
    resolved, _, _ = resolve_safe_path(path, base_dir=base_dir, allow_nonexistent_tail=False)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(resolved, flags)
    try:
        st = os.fstat(fd)
        require(stat.S_ISREG(st.st_mode), f"Not a regular file: {resolved!r}")
        chunks = []
        while True:
            chunk = os.read(fd, 1024 * 1024)
            if not chunk:
                break
            chunks.append(chunk)
        return b"".join(chunks)
    finally:
        os.close(fd)


def read_cached_bytes(repo_root, rel_path, bytes_cache=None):
    _validate_rel_path(rel_path)
    if bytes_cache is not None and rel_path in bytes_cache:
        return bytes_cache[rel_path]
    full_path = os.path.join(repo_root, rel_path)
    raw = read_regular_bytes(full_path)
    if bytes_cache is not None:
        bytes_cache[rel_path] = raw
    return raw


def decode_strict_utf8_lf(raw, *, label, require_trailing_lf=True, allow_empty=False):
    require(isinstance(raw, (bytes, bytearray)), f"{label}: expected bytes")
    data = bytes(raw)
    require(not data.startswith(b"\xef\xbb\xbf"), f"{label}: UTF-8 BOM rejected")
    require(b"\x00" not in data, f"{label}: NUL byte rejected")
    require(b"\r" not in data, f"{label}: CR byte rejected")
    if not allow_empty:
        require(len(data) > 0, f"{label}: empty file rejected")
    if require_trailing_lf and len(data) > 0:
        require(data.endswith(b"\n"), f"{label}: missing trailing LF")
    try:
        text = data.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{label}: invalid UTF-8: {exc}") from exc
    for ch in text:
        require(ch not in _FORBIDDEN_TEXT_CHARS, f"{label}: forbidden separator U+{ord(ch):04X}")
        code = ord(ch)
        require(not (0xD800 <= code <= 0xDFFF), f"{label}: unpaired UTF-16 surrogate rejected")
    return text


def split_lf_lines(text):
    require("\r" not in text, "CR not allowed in LF-only text")
    if not text:
        return []
    body = text[:-1] if text.endswith("\n") else text
    return body.split("\n")


def _validate_json_strings(node, label):
    if isinstance(node, str):
        _check_no_nul_or_surrogates(node, label)
    elif isinstance(node, list):
        for item in node:
            _validate_json_strings(item, label)
    elif isinstance(node, dict):
        for k, v in node.items():
            require(isinstance(k, str), f"{label}: non-string JSON key")
            _check_no_nul_or_surrogates(k, label)
            _validate_json_strings(v, label)


def parse_strict_json_bytes(raw, *, label, require_trailing_lf=True):
    text = decode_strict_utf8_lf(raw, label=label, require_trailing_lf=require_trailing_lf)

    def _reject_constant(token):
        raise ValueError(f"{label}: non-standard JSON constant rejected: {token!r}")

    def _parse_int(token):
        val = int(token)
        if val == 0 and token.startswith("-"):
            raise ValueError(f"{label}: negative zero integer rejected: {token!r}")
        return val

    def _parse_float(token):
        val = float(token)
        if not math.isfinite(val):
            raise ValueError(f"{label}: float overflow rejected: {token!r}")
        if val == 0.0:
            if math.copysign(1.0, val) < 0.0:
                raise ValueError(f"{label}: negative zero float rejected: {token!r}")
            try:
                dec = Decimal(token)
            except InvalidOperation as exc:
                raise ValueError(f"{label}: invalid float token: {token!r}") from exc
            if dec != 0:
                raise ValueError(f"{label}: float underflow rejected: {token!r}")
        return val

    def _pairs_hook(pairs):
        out = {}
        for k, v in pairs:
            _check_no_nul_or_surrogates(k, label)
            if k in out:
                raise ValueError(f"{label}: duplicate JSON key rejected: {k!r}")
            out[k] = v
        return out

    try:
        parsed = json.loads(
            text,
            parse_constant=_reject_constant,
            parse_int=_parse_int,
            parse_float=_parse_float,
            object_pairs_hook=_pairs_hook,
        )
    except json.JSONDecodeError as exc:
        raise ValueError(f"{label}: JSON decode error: {exc}") from exc
    _validate_json_strings(parsed, label)
    return parsed


def load_strict_json_file(path, *, require_trailing_lf=True, base_dir=None):
    raw = read_regular_bytes(path, base_dir=base_dir)
    return parse_strict_json_bytes(raw, label=os.fspath(path), require_trailing_lf=require_trailing_lf)


def load_cached_json(repo_root, rel_path, bytes_cache=None, *, require_trailing_lf=None):
    raw = read_cached_bytes(repo_root, rel_path, bytes_cache)
    if require_trailing_lf is None:
        require_trailing_lf = rel_path not in NO_TRAILING_LF_JSON
    return parse_strict_json_bytes(raw, label=rel_path, require_trailing_lf=require_trailing_lf)


def dump_strict_json(obj, **kwargs):
    return json.dumps(obj, allow_nan=False, **kwargs)


def load_points_from_bytes(raw, *, label, is_json=None, require_trailing_lf=None):
    """
    Strictly parse a witness point set (.json or common-denominator .txt) from
    raw bytes without re-opening the file on disk.
    Returns (N, d, M, pts_int).
    """
    if is_json is None:
        is_json = label.endswith(".json")
    if is_json:
        if require_trailing_lf is None:
            require_trailing_lf = label not in NO_TRAILING_LF_JSON
        data = parse_strict_json_bytes(raw, label=label, require_trailing_lf=require_trailing_lf)
        require(isinstance(data, dict), f"{label}: witness JSON must be object")
        raw_pts = data["points"]
        require(isinstance(raw_pts, list) and len(raw_pts) > 0, f"{label}: empty points list")
        pts_frac = []
        for row in raw_pts:
            require(isinstance(row, list) and len(row) > 0, f"{label}: invalid point row")
            pts_frac.append(tuple(Fraction(str(v)) for v in row))
        d = require_int(data.get("d", len(pts_frac[0])), f"{label}: d", min_value=1)
        n = require_int(data.get("N", len(pts_frac)), f"{label}: N", min_value=1)
        require(len(pts_frac) == n, f"{label}: expected {n} points, got {len(pts_frac)}")
        require(all(len(p) == d for p in pts_frac), f"{label}: dimension mismatch")
        require(
            all(0 <= x < 1 for p in pts_frac for x in p),
            f"{label}: coordinate out of [0, 1)",
        )
        den = 1
        for p in pts_frac:
            for x in p:
                den = math.lcm(den, x.denominator)
        pts_int = [tuple(int(x * den) for x in p) for p in pts_frac]
        return n, d, den, pts_int

    text = decode_strict_utf8_lf(
        raw,
        label=label,
        require_trailing_lf=True if require_trailing_lf is None else require_trailing_lf,
    )
    lines = [
        line.strip()
        for line in split_lf_lines(text)
        if line.strip() and not line.strip().startswith("#")
    ]
    require(len(lines) >= 2, f"{label}: empty point set")
    m = int(lines[0])
    require(m > 0, f"{label}: denominator M must be positive")
    pts_int = [tuple(int(tok) for tok in r.split()) for r in lines[1:]]
    n = len(pts_int)
    require(n > 0, f"{label}: empty point set")
    d = len(pts_int[0])
    require(d > 0 and all(len(row) == d for row in pts_int), f"{label}: inconsistent point dimension")
    require(
        all(0 <= x < m for row in pts_int for x in row),
        f"{label}: coordinate out of [0, M)",
    )
    return n, d, m, pts_int


def validate_orcid(orcid):
    require(isinstance(orcid, str), "ORCID must be a string")
    require(_ORCID_RE.fullmatch(orcid) is not None, f"Invalid ASCII ORCID format: {orcid!r}")
    digits = orcid.replace("-", "")
    total = 0
    for ch in digits[:-1]:
        total = (total + int(ch)) * 2
    rem = total % 11
    check = (12 - rem) % 11
    expected = "X" if check == 10 else str(check)
    require(digits[-1] == expected, f"Invalid ISO 7064 MOD 11-2 ORCID checksum: {orcid!r}")


def validate_zenodo_metadata(raw, *, label=".zenodo.json"):
    doc = parse_strict_json_bytes(raw, label=label, require_trailing_lf=True)
    require(isinstance(doc, dict), f"{label}: top-level must be JSON object")
    expected_keys = {
        "title", "upload_type", "description", "creators",
        "license", "version", "keywords",
    }
    require(
        set(doc.keys()) == expected_keys,
        f"{label}: unexpected key set {sorted(doc.keys())}",
    )
    require(doc["title"] == EXPECTED_ZENODO_TITLE, f"{label}: title mismatch")
    require(doc["upload_type"] == "dataset", f"{label}: upload_type must be 'dataset'")
    require(doc["description"] == EXPECTED_ZENODO_DESCRIPTION, f"{label}: description mismatch")
    require(doc["license"] == "MIT", f"{label}: license must be 'MIT'")
    require(doc["version"] == "v1.0.1", f"{label}: version must be 'v1.0.1'")
    require(doc["keywords"] == EXPECTED_ZENODO_KEYWORDS, f"{label}: keywords mismatch")

    creators = doc["creators"]
    require(isinstance(creators, list) and len(creators) == 1, f"{label}: expected single creator")
    creator = creators[0]
    require(isinstance(creator, dict), f"{label}: creator must be object")
    require(
        set(creator.keys()) == {"name", "affiliation", "orcid"},
        f"{label}: unexpected creator keys {sorted(creator.keys())}",
    )
    require(creator["name"] == EXPECTED_ZENODO_CREATOR["name"], f"{label}: creator name mismatch")
    require(
        creator["affiliation"] == EXPECTED_ZENODO_CREATOR["affiliation"],
        f"{label}: creator affiliation mismatch",
    )
    validate_orcid(creator["orcid"])
    require(creator["orcid"] == EXPECTED_ZENODO_CREATOR["orcid"], f"{label}: creator ORCID mismatch")
    return doc


def _raise_walk_error(err):
    raise ValueError(f"Unreadable directory during tree scan: {err}") from err


_GIT_TOP_ALLOWED_FILES = frozenset(
    {
        "HEAD",
        "ORIG_HEAD",
        "FETCH_HEAD",
        "MERGE_HEAD",
        "CHERRY_PICK_HEAD",
        "REVERT_HEAD",
        "COMMIT_EDITMSG",
        "MERGE_MSG",
        "MERGE_MODE",
        "SQUASH_MSG",
        "AUTO_MERGE",
        "config",
        "description",
        "index",
        "packed-refs",
        "shallow",
        "commondir",
        "gitdir",
        "gc.log",
        "gc.pid",
        "index.lock",
        "HEAD.lock",
        "config.lock",
    }
)
_GIT_TOP_ALLOWED_DIRS = frozenset(
    {"branches", "hooks", "info", "logs", "objects", "refs", "rr-cache", "rebase-merge", "rebase-apply", "modules"}
)
_HEX2_RE = re.compile(r"^[0-9a-f]{2}$")
_HEX38_RE = re.compile(r"^[0-9a-f]{38}$")


def _validate_git_ref_name(ref_name):
    require(ref_name.startswith("refs/"), f"Invalid .git ref target: {ref_name!r}")
    require(not ref_name.endswith("/"), f"Invalid trailing slash in .git ref: {ref_name!r}")
    require("\\" not in ref_name, f"Backslash in .git ref: {ref_name!r}")
    require("@{" not in ref_name, f"Invalid '@{{' sequence in .git ref: {ref_name!r}")
    segs = ref_name.split("/")
    require(len(segs) >= 2, f"Too few segments in .git ref: {ref_name!r}")
    for seg in segs:
        require(
            seg not in ("", ".", "..")
            and ".." not in seg
            and not seg.startswith(".")
            and not seg.endswith(".")
            and not seg.endswith(".lock"),
            f"Unsafe segment in .git ref: {ref_name!r}",
        )
        for ch in seg:
            code = ord(ch)
            require(
                code >= 0x21 and code != 0x7F and ch not in " ~^:?*[\\",
                f"Illegal character in .git ref: {ref_name!r}",
            )


def validate_git_dir(git_dir):
    st = os.lstat(git_dir)
    require(
        not stat.S_ISLNK(st.st_mode) and stat.S_ISDIR(st.st_mode),
        f"Invalid .git directory: {git_dir!r}",
    )

    head_path = os.path.join(git_dir, "HEAD")
    head_raw = read_regular_bytes(head_path)
    head_text = decode_strict_utf8_lf(head_raw, label=".git/HEAD", require_trailing_lf=True)
    head_lines = split_lf_lines(head_text)
    require(len(head_lines) == 1, ".git/HEAD must have exactly one line")
    head_line = head_lines[0]
    if head_line.startswith("ref: "):
        _validate_git_ref_name(head_line[5:])
    else:
        require(_HEX_SHA_RE.fullmatch(head_line) is not None, f"Invalid detached .git/HEAD: {head_line!r}")

    cfg_path = os.path.join(git_dir, "config")
    cfg_raw = read_regular_bytes(cfg_path)
    cfg_text = decode_strict_utf8_lf(cfg_raw, label=".git/config", require_trailing_lf=False)
    require("[core]" in cfg_text, ".git/config missing [core] section")

    for sub in ("objects", "refs"):
        sub_path = os.path.join(git_dir, sub)
        sub_st = os.lstat(sub_path)
        require(
            not stat.S_ISLNK(sub_st.st_mode) and stat.S_ISDIR(sub_st.st_mode),
            f"Invalid .git/{sub} directory",
        )

    # Validate top-level .git entries against genuine Git layout
    for entry in sorted(os.listdir(git_dir)):
        full = os.path.join(git_dir, entry)
        est = os.lstat(full)
        require(not stat.S_ISLNK(est.st_mode), f"Symlink entry rejected in .git: {entry!r}")
        if stat.S_ISDIR(est.st_mode):
            require(entry in _GIT_TOP_ALLOWED_DIRS, f"Unexpected top-level directory in .git: {entry!r}")
        elif stat.S_ISREG(est.st_mode):
            require(entry in _GIT_TOP_ALLOWED_FILES, f"Unexpected top-level file in .git: {entry!r}")
        else:
            raise ValueError(f"Non-regular entry rejected in .git: {entry!r}")

    # Validate .git/objects structure
    objects_dir = os.path.join(git_dir, "objects")
    for entry in sorted(os.listdir(objects_dir)):
        full = os.path.join(objects_dir, entry)
        est = os.lstat(full)
        require(not stat.S_ISLNK(est.st_mode) and stat.S_ISDIR(est.st_mode), f"Invalid .git/objects entry: {entry!r}")
        if entry in ("info", "pack"):
            continue
        require(_HEX2_RE.fullmatch(entry) is not None, f"Unexpected directory in .git/objects: {entry!r}")
        for obj_name in sorted(os.listdir(full)):
            obj_full = os.path.join(full, obj_name)
            ost = os.lstat(obj_full)
            require(
                not stat.S_ISLNK(ost.st_mode) and stat.S_ISREG(ost.st_mode) and _HEX38_RE.fullmatch(obj_name) is not None,
                f"Invalid loose object in .git/objects/{entry}: {obj_name!r}",
            )

    # Validate .git/refs structure
    refs_dir = os.path.join(git_dir, "refs")
    for entry in sorted(os.listdir(refs_dir)):
        full = os.path.join(refs_dir, entry)
        est = os.lstat(full)
        require(not stat.S_ISLNK(est.st_mode) and stat.S_ISDIR(est.st_mode), f"Invalid .git/refs entry: {entry!r}")
        require(entry in ("heads", "tags", "remotes", "notes", "replace", "stash"), f"Unexpected .git/refs dir: {entry!r}")

    for dirpath, dirnames, filenames in os.walk(
        git_dir, topdown=True, followlinks=False, onerror=_raise_walk_error
    ):
        for dname in dirnames:
            full = os.path.join(dirpath, dname)
            dst = os.lstat(full)
            require(not stat.S_ISLNK(dst.st_mode), f"Symlink directory rejected inside .git: {full!r}")
        for fname in filenames:
            full = os.path.join(dirpath, fname)
            fst = os.lstat(full)
            require(not stat.S_ISLNK(fst.st_mode), f"Symlink file rejected inside .git: {full!r}")
            require(stat.S_ISREG(fst.st_mode), f"Non-regular file rejected inside .git: {full!r}")
            require(not fname.lower().endswith(".py"), f"Python source rejected inside .git: {full!r}")


def _expected_parent_dirs():
    dirs = set()
    for rel in EXPECTED_RELEASE_FILES:
        parts = rel.split("/")[:-1]
        for idx in range(len(parts)):
            dirs.add("/".join(parts[: idx + 1]))
    return frozenset(dirs)


EXPECTED_RELEASE_DIRS = _expected_parent_dirs()


def verify_sha256sums(repo_root, *, bytes_cache=None, allow_missing_canonical_figure=False):
    """
    Validate .zenodo.json closed schema, recursive repository inventory, .git
    integrity (if present), SHA256SUMS manifest format/order/hashes, Python
    source UTF-8/LF/AST validity, and pinned immutable release digests.
    """
    root = resolve_repo_root(repo_root)
    cache = {} if bytes_cache is None else bytes_cache

    # 1. Semantic closed-schema validation of .zenodo.json first
    zenodo_raw = read_cached_bytes(root, ".zenodo.json", cache)
    validate_zenodo_metadata(zenodo_raw, label=".zenodo.json")

    # 2. Recursive repository inventory scan (followlinks=False, onerror raising)
    disk_files = set()
    disk_dirs = set()
    for dirpath, dirnames, filenames in os.walk(
        root, topdown=True, followlinks=False, onerror=_raise_walk_error
    ):
        rel_dir = "" if dirpath == root else os.path.relpath(dirpath, root).replace(os.sep, "/")
        if dirpath == root and ".git" in dirnames:
            validate_git_dir(os.path.join(root, ".git"))
            dirnames.remove(".git")
        for dname in list(dirnames):
            full_d = os.path.join(dirpath, dname)
            dst = os.lstat(full_d)
            require(not stat.S_ISLNK(dst.st_mode), f"Symlink directory rejected in repository: {full_d!r}")
            require(stat.S_ISDIR(dst.st_mode), f"Non-directory entry rejected: {full_d!r}")
            rel_sub = dname if not rel_dir else f"{rel_dir}/{dname}"
            disk_dirs.add(rel_sub)
        for fname in filenames:
            full_f = os.path.join(dirpath, fname)
            fst = os.lstat(full_f)
            require(not stat.S_ISLNK(fst.st_mode), f"Symlink file rejected in repository: {full_f!r}")
            require(stat.S_ISREG(fst.st_mode), f"Non-regular file rejected in repository: {full_f!r}")
            rel_f = fname if not rel_dir else f"{rel_dir}/{fname}"
            disk_files.add(rel_f)

    expected_on_disk = EXPECTED_RELEASE_FILES | {"SHA256SUMS"}
    canonical_absent = (
        bool(allow_missing_canonical_figure) and CANONICAL_FIGURE_REL not in disk_files
    )
    surplus = sorted(disk_files - expected_on_disk)
    missing = sorted(
        (expected_on_disk - disk_files)
        - ({CANONICAL_FIGURE_REL} if canonical_absent else set())
    )
    require(not surplus, f"Surplus/unlisted repository files rejected: {surplus[:5]}")
    require(not missing, f"Missing repository files: {missing[:5]}")
    surplus_dirs = sorted(disk_dirs - EXPECTED_RELEASE_DIRS)
    require(not surplus_dirs, f"Surplus repository directories rejected: {surplus_dirs[:5]}")

    # 3. Parse and validate SHA256SUMS strictly
    manifest_raw = read_cached_bytes(root, "SHA256SUMS", cache)
    manifest_text = decode_strict_utf8_lf(manifest_raw, label="SHA256SUMS", require_trailing_lf=True)
    manifest_lines = split_lf_lines(manifest_text)
    require(
        len(manifest_lines) == len(EXPECTED_RELEASE_FILES),
        f"SHA256SUMS entry count mismatch: got {len(manifest_lines)}, expected {len(EXPECTED_RELEASE_FILES)}",
    )
    manifest = {}
    ordered_paths = []
    for idx, line in enumerate(manifest_lines, 1):
        match = _SHA256_LINE_RE.fullmatch(line)
        require(match is not None, f"SHA256SUMS malformed line {idx}: {line!r}")
        digest, rel = match.group(1), match.group(2)
        _validate_rel_path(rel)
        require(rel not in manifest, f"SHA256SUMS duplicate path: {rel!r}")
        manifest[rel] = digest
        ordered_paths.append(rel)

    require(ordered_paths == sorted(ordered_paths), "SHA256SUMS entries are not in sorted order")
    require(
        set(manifest.keys()) == EXPECTED_RELEASE_FILES,
        "SHA256SUMS file set does not match release inventory",
    )

    # 4. Strict UTF-8 LF-only + ast.parse check on all release .py scripts
    for rel in sorted(p for p in EXPECTED_RELEASE_FILES if p.endswith(".py")):
        py_raw = read_cached_bytes(root, rel, cache)
        py_src = decode_strict_utf8_lf(py_raw, label=rel, require_trailing_lf=True)
        try:
            ast.parse(py_src, filename=rel)
        except SyntaxError as exc:
            raise ValueError(f"Python syntax error in {rel}: {exc}") from exc

    # 5. Verify SHA-256 of every tracked release file using cached bytes
    for rel in sorted(EXPECTED_RELEASE_FILES):
        if canonical_absent and rel == CANONICAL_FIGURE_REL:
            continue
        raw = read_cached_bytes(root, rel, cache)
        actual = hashlib.sha256(raw).hexdigest()
        require(
            actual == manifest[rel],
            f"SHA256SUMS digest mismatch for {rel}: actual={actual}, manifest={manifest[rel]}",
        )

    # 6. Verify ALL pinned immutable release digests (immune to local SHA256SUMS refresh)
    for rel, pinned in sorted(IMMUTABLE_RELEASE_SHA256.items()):
        require(
            manifest[rel] == pinned,
            f"Pinned immutable manifest digest mismatch for {rel}: manifest={manifest[rel]}, pinned={pinned}",
        )
        if canonical_absent and rel == CANONICAL_FIGURE_REL:
            continue
        raw = read_cached_bytes(root, rel, cache)
        actual = hashlib.sha256(raw).hexdigest()
        require(
            actual == pinned,
            f"Pinned immutable file digest mismatch for {rel}: actual={actual}, pinned={pinned}",
        )

    return {
        "verified": True,
        "files_checked": len(EXPECTED_RELEASE_FILES),
        "immutable_pinned": len(IMMUTABLE_RELEASE_SHA256),
        "repo_root": root,
    }


def collect_protected_repo_targets(repo_root, *, allow_canonical_figure=False):
    """
    Collect protected (st_dev, st_ino) pairs and lowercase paths for all files
    in repo_root (plus .git if present). When allow_canonical_figure is True,
    CANONICAL_FIGURE_REL is excluded from protected_inodes/paths and returned
    separately.
    """
    root = resolve_repo_root(repo_root)
    protected_inodes = set()
    protected_paths_lower = set()
    canonical_png_path = os.path.join(root, CANONICAL_FIGURE_REL)
    canonical_png_inode = None

    for dirpath, dirnames, filenames in os.walk(
        root, topdown=True, followlinks=False, onerror=_raise_walk_error
    ):
        for fname in filenames:
            full = os.path.join(dirpath, fname)
            st = os.lstat(full)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            if allow_canonical_figure and rel == CANONICAL_FIGURE_REL:
                canonical_png_inode = (st.st_dev, st.st_ino)
                continue
            protected_inodes.add((st.st_dev, st.st_ino))
            protected_paths_lower.add(_norm_case_nfc(full))
        for dname in dirnames:
            full_d = os.path.join(dirpath, dname)
            st_d = os.lstat(full_d)
            protected_inodes.add((st_d.st_dev, st_d.st_ino))
    return {
        "repo_root": root,
        "protected_inodes": protected_inodes,
        "protected_paths_lower": protected_paths_lower,
        "canonical_png_path": canonical_png_path,
        "canonical_png_inode": canonical_png_inode,
    }


def bind_output_target(raw_out_path, repo_root, *, allow_canonical_figure=False):
    """
    Bind output directory (or nearest existing ancestor via O_NOFOLLOW) BEFORE
    preflight. Rejects symlinks, directories, FIFOs, .git paths, and all
    protected repository files (including hardlinks and case-insensitive aliases).
    """
    root = resolve_repo_root(repo_root)
    resolved_out, ancestor, missing = resolve_safe_path(
        raw_out_path, allow_nonexistent_tail=True
    )
    out_dir_path = os.path.dirname(resolved_out)
    target_name = os.path.basename(resolved_out)
    require(
        target_name not in ("", ".", ".."),
        f"Invalid output filename: {raw_out_path!r}",
    )

    # Reject any .git path component
    for comp in resolved_out.split("/"):
        require(comp.lower() != ".git", f"Refusing output path inside .git: {resolved_out!r}")
    git_dir = os.path.join(root, ".git")
    if os.path.exists(git_dir):
        require(
            not is_path_within_dir(resolved_out, git_dir),
            f"Refusing output path inside .git: {resolved_out!r}",
        )

    protected = collect_protected_repo_targets(
        root, allow_canonical_figure=allow_canonical_figure
    )
    canonical_png_path = protected["canonical_png_path"]
    canonical_fig_dir = os.path.dirname(canonical_png_path)

    is_canonical = False
    if allow_canonical_figure:
        if (
            _norm_case_nfc(target_name) == _norm_case_nfc(os.path.basename(canonical_png_path))
            and os.path.exists(out_dir_path)
            and paths_alias(out_dir_path, canonical_fig_dir)
        ):
            is_canonical = True
            target_name = os.path.basename(canonical_png_path)
            resolved_out = canonical_png_path
            out_dir_path = canonical_fig_dir

    require(
        _norm_case_nfc(resolved_out) not in protected["protected_paths_lower"],
        f"Refusing to overwrite protected repository file: {resolved_out!r}",
    )

    if is_path_within_dir(resolved_out, root) or is_path_within_dir(out_dir_path, root):
        require(
            is_canonical,
            f"Refusing to write non-canonical file inside repository: {resolved_out!r}",
        )

    # Determine nearest existing directory ancestor and missing subdir components
    if not missing:
        st_out = os.lstat(resolved_out)
        require(not stat.S_ISLNK(st_out.st_mode), f"Output target is a symlink: {resolved_out!r}")
        require(not stat.S_ISDIR(st_out.st_mode), f"Output target is a directory: {resolved_out!r}")
        require(stat.S_ISREG(st_out.st_mode), f"Output target is not a regular file: {resolved_out!r}")
        key = (st_out.st_dev, st_out.st_ino)
        require(
            key not in protected["protected_inodes"],
            f"Output target aliases a protected repository file (hardlink/inode match): {resolved_out!r}",
        )
        dir_ancestor = out_dir_path
        missing_dirs = []
    else:
        # missing includes target_name as its final element
        missing_dirs = list(missing[:-1])
        dir_ancestor = ancestor

    # Open dir_ancestor with O_RDONLY | O_DIRECTORY | O_NOFOLLOW BEFORE preflight
    open_flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    ancestor_fd = os.open(dir_ancestor, open_flags)
    try:
        st_anc = os.fstat(ancestor_fd)
        require(stat.S_ISDIR(st_anc.st_mode), f"Output ancestor is not a directory: {dir_ancestor!r}")
    except Exception:
        os.close(ancestor_fd)
        raise

    return {
        "resolved_out": resolved_out,
        "out_dir_path": out_dir_path,
        "target_name": target_name,
        "ancestor_fd": ancestor_fd,
        "missing_dirs": missing_dirs,
        "is_canonical": is_canonical,
        "protected_inodes": protected["protected_inodes"],
    }


def materialize_bound_dir_fd(binding):
    """
    Create any missing output subdirectories relative to binding['ancestor_fd']
    using dir_fd-relative mkdir/open(O_NOFOLLOW) and return the bound leaf dir_fd.
    """
    cur_fd = os.dup(binding["ancestor_fd"])
    open_flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        for comp in binding["missing_dirs"]:
            try:
                os.mkdir(comp, 0o755, dir_fd=cur_fd)
            except FileExistsError:
                pass
            nxt_fd = os.open(comp, open_flags, dir_fd=cur_fd)
            os.close(cur_fd)
            cur_fd = nxt_fd
            st = os.fstat(cur_fd)
            require(stat.S_ISDIR(st.st_mode), f"Non-directory encountered at {comp!r}")
        return cur_fd
    except Exception:
        os.close(cur_fd)
        raise


def atomic_publish_bytes(binding, data):
    """
    Publish bytes atomically into the bound output directory via dir_fd-relative
    O_EXCL|O_NOFOLLOW staging file, fsync, and os.replace.
    """
    out_dir_fd = materialize_bound_dir_fd(binding)
    target_name = binding["target_name"]
    tmp_name = f".{target_name}.stage.{os.getpid()}.{secrets.token_hex(8)}"
    try:
        # Re-check existing target via dir_fd without following symlinks
        try:
            st = os.stat(target_name, dir_fd=out_dir_fd, follow_symlinks=False)
        except FileNotFoundError:
            st = None
        if st is not None:
            require(not stat.S_ISLNK(st.st_mode), f"Output target became a symlink: {target_name!r}")
            require(not stat.S_ISDIR(st.st_mode), f"Output target is a directory: {target_name!r}")
            require(stat.S_ISREG(st.st_mode), f"Output target is not a regular file: {target_name!r}")
            require(
                (st.st_dev, st.st_ino) not in binding["protected_inodes"],
                f"Output target aliases a protected repository file: {target_name!r}",
            )

        wflags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
        stage_fd = os.open(tmp_name, wflags, 0o644, dir_fd=out_dir_fd)
        try:
            view = memoryview(data)
            written = 0
            while written < len(view):
                n = os.write(stage_fd, view[written:])
                require(n > 0, "Short write while staging output")
                written += n
            os.fsync(stage_fd)
        except Exception:
            os.close(stage_fd)
            try:
                os.unlink(tmp_name, dir_fd=out_dir_fd)
            except OSError:
                pass
            raise
        os.close(stage_fd)
        try:
            os.replace(tmp_name, target_name, src_dir_fd=out_dir_fd, dst_dir_fd=out_dir_fd)
        except Exception:
            try:
                os.unlink(tmp_name, dir_fd=out_dir_fd)
            except OSError:
                pass
            raise
    finally:
        os.close(out_dir_fd)


def atomic_write_file(path, data):
    """Atomic file write for standalone non-repository outputs using O_NOFOLLOW."""
    resolved, ancestor, missing = resolve_safe_path(path, allow_nonexistent_tail=True)
    target_name = os.path.basename(resolved)
    require(target_name not in ("", ".", ".."), f"Invalid output filename: {path!r}")
    if not missing:
        st = os.lstat(resolved)
        require(not stat.S_ISLNK(st.st_mode), f"Refusing to overwrite symlink: {resolved!r}")
        require(stat.S_ISREG(st.st_mode), f"Refusing to overwrite non-regular file: {resolved!r}")
        dir_ancestor = os.path.dirname(resolved)
        missing_dirs = []
    else:
        dir_ancestor = ancestor
        missing_dirs = list(missing[:-1])
    open_flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    anc_fd = os.open(dir_ancestor, open_flags)
    binding = {
        "resolved_out": resolved,
        "out_dir_path": os.path.dirname(resolved),
        "target_name": target_name,
        "ancestor_fd": anc_fd,
        "missing_dirs": missing_dirs,
        "is_canonical": False,
        "protected_inodes": set(),
    }
    try:
        atomic_publish_bytes(binding, data)
    finally:
        os.close(anc_fd)


def _validate_png_scanlines(raw_scanlines, width, height, bit_depth, color_type, interlace):
    samples = _PNG_SAMPLES_PER_PIXEL[color_type]
    pos = 0
    if interlace == 0:
        row_bytes = (width * samples * bit_depth + 7) // 8
        expected = height * (1 + row_bytes)
        require(
            len(raw_scanlines) == expected,
            f"PNG decompressed length mismatch: got {len(raw_scanlines)}, expected {expected}",
        )
        for _ in range(height):
            flt = raw_scanlines[pos]
            require(0 <= flt <= 4, f"Invalid PNG scanline filter byte: {flt}")
            pos += 1 + row_bytes
    else:
        for x0, y0, dx, dy in _ADAM7_PASSES:
            pw = (width - x0 + dx - 1) // dx if width > x0 else 0
            ph = (height - y0 + dy - 1) // dy if height > y0 else 0
            if pw == 0 or ph == 0:
                continue
            row_bytes = (pw * samples * bit_depth + 7) // 8
            for _ in range(ph):
                require(pos < len(raw_scanlines), "PNG interlaced scanline truncated")
                flt = raw_scanlines[pos]
                require(0 <= flt <= 4, f"Invalid PNG scanline filter byte: {flt}")
                pos += 1 + row_bytes
        require(
            pos == len(raw_scanlines),
            f"PNG interlaced decompressed length mismatch: consumed {pos}, total {len(raw_scanlines)}",
        )


def validate_png_bytes(png_bytes, *, max_bytes=153600):
    """
    Validate complete PNG binary structure, chunk CRCs, critical chunk rules,
    PLTE bounds, IDAT zlib framing, scanline filter bytes, IEND framing, size
    limit, and Pillow verify()/load()/palette bounds.
    """
    require(isinstance(png_bytes, (bytes, bytearray)), "PNG data must be bytes")
    data = bytes(png_bytes)
    require(len(data) <= max_bytes, f"PNG exceeds {max_bytes} bytes: {len(data)}")
    require(data.startswith(_PNG_MAGIC), "Invalid PNG magic signature")

    pos = len(_PNG_MAGIC)
    ihdr_count = 0
    plte_count = 0
    plte_entries = None
    iend_count = 0
    idat_seen = False
    idat_ended = False
    idat_chunks = []
    width = height = bit_depth = color_type = interlace = 0

    while pos < len(data):
        require(pos + 12 <= len(data), "Truncated PNG chunk header")
        length = struct.unpack_from(">I", data, pos)[0]
        require(length <= 0x7FFFFFFF, f"PNG chunk length exceeds 2^31-1: {length}")
        ctype = data[pos + 4 : pos + 8]
        require(
            all((65 <= b <= 90) or (97 <= b <= 122) for b in ctype),
            f"Invalid PNG chunk type bytes: {ctype!r}",
        )
        chunk_end = pos + 8 + length
        require(chunk_end + 4 <= len(data), f"Truncated PNG chunk {ctype!r}")
        cdata = data[pos + 8 : chunk_end]
        expected_crc = struct.unpack_from(">I", data, chunk_end)[0]
        actual_crc = zlib.crc32(ctype + cdata) & 0xFFFFFFFF
        require(actual_crc == expected_crc, f"PNG CRC mismatch in chunk {ctype!r}")
        pos = chunk_end + 4

        require(iend_count == 0, "Trailing chunk after PNG IEND")

        is_critical = (ctype[0] & 0x20) == 0
        if is_critical:
            require(
                ctype in _PNG_CRITICAL_CHUNKS,
                f"Unrecognized PNG critical chunk: {ctype!r}",
            )

        if ihdr_count == 0:
            require(ctype == b"IHDR", f"First PNG chunk must be IHDR, got {ctype!r}")
        if ctype == b"IHDR":
            ihdr_count += 1
            require(ihdr_count == 1, "Duplicate PNG IHDR chunk")
            require(length == 13, f"Invalid PNG IHDR length: {length}")
            width, height, bit_depth, color_type, comp, flt_m, interlace = struct.unpack(
                ">IIBBBBB", cdata
            )
            require(width > 0 and height > 0, f"Invalid PNG dimensions: {width}x{height}")
            require(color_type in _PNG_ALLOWED_BIT_DEPTHS, f"Invalid PNG color_type: {color_type}")
            require(
                bit_depth in _PNG_ALLOWED_BIT_DEPTHS[color_type],
                f"Invalid PNG bit_depth {bit_depth} for color_type {color_type}",
            )
            require(comp == 0, f"Invalid PNG compression method: {comp}")
            require(flt_m == 0, f"Invalid PNG filter method: {flt_m}")
            require(interlace in (0, 1), f"Invalid PNG interlace method: {interlace}")
        elif ctype == b"PLTE":
            plte_count += 1
            require(plte_count == 1, "Duplicate PNG PLTE chunk")
            require(not idat_seen, "PNG PLTE chunk after IDAT")
            require(
                color_type in (2, 3, 6),
                f"PNG PLTE chunk forbidden for color_type {color_type}",
            )
            require(length > 0 and length % 3 == 0, f"Invalid PNG PLTE length: {length}")
            max_plte_bytes = 3 * (1 << bit_depth) if color_type == 3 else 3 * 256
            require(
                length <= max_plte_bytes,
                f"PNG PLTE length {length} exceeds cap {max_plte_bytes}",
            )
            plte_entries = length // 3
        elif ctype == b"IDAT":
            require(not idat_ended, "Non-contiguous PNG IDAT chunks")
            idat_seen = True
            idat_chunks.append(cdata)
        elif ctype == b"IEND":
            require(length == 0, f"PNG IEND must be empty, got {length} bytes")
            iend_count += 1
            if idat_seen:
                idat_ended = True
        else:
            if idat_seen:
                idat_ended = True

    require(pos == len(data), "Trailing bytes after PNG stream")
    require(ihdr_count == 1, "Missing PNG IHDR chunk")
    require(iend_count == 1, "Missing PNG IEND chunk")
    require(idat_seen, "Missing PNG IDAT chunk")
    if color_type == 3:
        require(plte_count == 1 and plte_entries is not None, "Indexed PNG missing PLTE chunk")

    idat_all = b"".join(idat_chunks)
    decomp = zlib.decompressobj()
    try:
        raw_scanlines = decomp.decompress(idat_all) + decomp.flush()
    except zlib.error as exc:
        raise ValueError(f"PNG IDAT zlib decompression failed: {exc}") from exc
    require(decomp.eof, "PNG IDAT zlib stream did not reach EOF")
    require(not decomp.unused_data, "PNG IDAT contains unused trailing zlib data")
    _validate_png_scanlines(raw_scanlines, width, height, bit_depth, color_type, interlace)

    from PIL import Image

    with Image.open(io.BytesIO(data)) as im_verify:
        im_verify.verify()
    with Image.open(io.BytesIO(data)) as im_load:
        im_load.load()
        require(
            im_load.size == (width, height),
            f"Pillow dimensions {im_load.size} != IHDR {(width, height)}",
        )
        if color_type == 3:
            require(im_load.mode == "P", f"Indexed PNG expected mode 'P', got {im_load.mode!r}")
            pal = im_load.getpalette()
            require(
                pal is not None and len(pal) == plte_entries * 3,
                "Pillow palette size mismatch",
            )
            lo_idx, hi_idx = im_load.getextrema()
            require(
                0 <= lo_idx <= hi_idx < plte_entries,
                f"Palette pixel index out of range: [{lo_idx}, {hi_idx}] vs {plte_entries}",
            )

    return {
        "width": width,
        "height": height,
        "bit_depth": bit_depth,
        "color_type": color_type,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def _make_chunk(ctype, cdata):
    crc = zlib.crc32(ctype + cdata) & 0xFFFFFFFF
    return struct.pack(">I", len(cdata)) + ctype + cdata + struct.pack(">I", crc)


def _make_valid_indexed_png():
    ihdr = struct.pack(">IIBBBBB", 2, 2, 8, 3, 0, 0, 0)
    plte = bytes([255, 0, 0, 0, 255, 0])
    scanlines = bytes([0, 0, 1, 0, 1, 0])
    idat = zlib.compress(scanlines)
    return (
        _PNG_MAGIC
        + _make_chunk(b"IHDR", ihdr)
        + _make_chunk(b"PLTE", plte)
        + _make_chunk(b"IDAT", idat)
        + _make_chunk(b"IEND", b"")
    )


def _expect_value_error(label, fn):
    try:
        fn()
    except ValueError:
        return
    raise ValueError(f"Self-test negative control missed: {label}")


def run_selftest(repo_root=None):
    root = resolve_repo_root(repo_root)

    # 1. Strict text/JSON controls
    _expect_value_error("utf8-bom", lambda: decode_strict_utf8_lf(b"\xef\xbb\xbfok\n", label="t"))
    _expect_value_error("cr", lambda: decode_strict_utf8_lf(b"ok\r\n", label="t"))
    _expect_value_error("nul", lambda: decode_strict_utf8_lf(b"a\x00b\n", label="t"))
    _expect_value_error("no-lf", lambda: decode_strict_utf8_lf(b"ok", label="t", require_trailing_lf=True))
    for sep in ("\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"):
        _expect_value_error(
            f"sep-{ord(sep):04x}",
            lambda s=sep: decode_strict_utf8_lf((f"a{s}b\n").encode("utf-8"), label="t"),
        )
    _expect_value_error("dup-key", lambda: parse_strict_json_bytes(b'{"a":1,"a":2}\n', label="j"))
    _expect_value_error("nan", lambda: parse_strict_json_bytes(b'{"a":NaN}\n', label="j"))
    _expect_value_error("inf", lambda: parse_strict_json_bytes(b'{"a":Infinity}\n', label="j"))
    _expect_value_error("neg-zero-int", lambda: parse_strict_json_bytes(b'{"a":-0}\n', label="j"))
    _expect_value_error("neg-zero-float", lambda: parse_strict_json_bytes(b'{"a":-0.0}\n', label="j"))
    _expect_value_error("overflow-float", lambda: parse_strict_json_bytes(b'{"a":1e400}\n', label="j"))
    _expect_value_error("underflow-float", lambda: parse_strict_json_bytes(b'{"a":1e-400}\n', label="j"))
    _expect_value_error("json-nul", lambda: parse_strict_json_bytes(b'{"a":"x\\u0000y"}\n', label="j"))
    _expect_value_error("json-surrogate", lambda: parse_strict_json_bytes(b'{"a":"\\ud800"}\n', label="j"))
    _expect_value_error("bool-int", lambda: require_int(True, "x"))

    # 2. Closed-schema .zenodo.json + ORCID controls
    base_zenodo = parse_strict_json_bytes(read_regular_bytes(os.path.join(root, ".zenodo.json")), label=".zenodo.json")
    validate_zenodo_metadata(read_regular_bytes(os.path.join(root, ".zenodo.json")))
    _expect_value_error("orcid-bad-check", lambda: validate_orcid("0009-0002-3379-4541"))
    _expect_value_error("orcid-unicode-digit", lambda: validate_orcid("\u0660009-0002-3379-4540"))

    def _mut_zenodo(fn):
        doc = copy.deepcopy(base_zenodo)
        fn(doc)
        return (dump_strict_json(doc, indent=2) + "\n").encode("utf-8")

    _expect_value_error("zenodo-version", lambda: validate_zenodo_metadata(_mut_zenodo(lambda d: d.update(version="v1.0.0"))))
    _expect_value_error("zenodo-extra-key", lambda: validate_zenodo_metadata(_mut_zenodo(lambda d: d.update(extra=1))))
    _expect_value_error(
        "zenodo-bad-orcid",
        lambda: validate_zenodo_metadata(_mut_zenodo(lambda d: d["creators"][0].update(orcid="0009-0002-3379-4541"))),
    )

    # 3. Path traversal / symlink / .git / PNG controls in temp dir
    with tempfile.TemporaryDirectory() as tmp:
        real_dir = os.path.join(tmp, "real")
        os.mkdir(real_dir)
        sym_dir = os.path.join(tmp, "sym")
        os.symlink(real_dir, sym_dir)
        _expect_value_error("sym-dotdot", lambda: resolve_safe_path(os.path.join(sym_dir, "..", "real")))

        bad_git = os.path.join(tmp, "bad_git")
        os.mkdir(bad_git)
        os.mkdir(os.path.join(bad_git, "objects"))
        os.mkdir(os.path.join(bad_git, "refs"))
        with open(os.path.join(bad_git, "config"), "wb") as fh:
            fh.write(b"[core]\n")
        with open(os.path.join(bad_git, "HEAD"), "wb") as fh:
            fh.write(b"ref: refs/heads/../../evil\n")
        _expect_value_error("git-head-dotdot", lambda: validate_git_dir(bad_git))

    # 4. PNG validation controls
    good_png = _make_valid_indexed_png()
    validate_png_bytes(good_png)
    _expect_value_error("png-magic", lambda: validate_png_bytes(b"X" + good_png[1:]))
    _expect_value_error("png-trailing", lambda: validate_png_bytes(good_png + b"\x00"))
    _expect_value_error("png-size-cap", lambda: validate_png_bytes(good_png, max_bytes=len(good_png) - 1))

    ihdr = struct.pack(">IIBBBBB", 2, 2, 8, 3, 0, 0, 0)
    plte = bytes([255, 0, 0, 0, 255, 0])
    bad_filter_idat = zlib.compress(bytes([5, 0, 1, 0, 1, 0]))
    _expect_value_error(
        "png-filter-5",
        lambda: validate_png_bytes(
            _PNG_MAGIC + _make_chunk(b"IHDR", ihdr) + _make_chunk(b"PLTE", plte)
            + _make_chunk(b"IDAT", bad_filter_idat) + _make_chunk(b"IEND", b"")
        ),
    )
    _expect_value_error(
        "png-unknown-critical",
        lambda: validate_png_bytes(
            _PNG_MAGIC + _make_chunk(b"IHDR", ihdr) + _make_chunk(b"PLTE", plte)
            + _make_chunk(b"ABCD", b"123") + _make_chunk(b"IDAT", zlib.compress(bytes([0, 0, 1, 0, 1, 0])))
            + _make_chunk(b"IEND", b"")
        ),
    )
    ihdr_1bit = struct.pack(">IIBBBBB", 2, 2, 1, 3, 0, 0, 0)
    plte_3entries = bytes([255, 0, 0, 0, 255, 0, 0, 0, 255])
    _expect_value_error(
        "png-plte-cap",
        lambda: validate_png_bytes(
            _PNG_MAGIC + _make_chunk(b"IHDR", ihdr_1bit) + _make_chunk(b"PLTE", plte_3entries)
            + _make_chunk(b"IDAT", zlib.compress(bytes([0, 0, 0, 0]))) + _make_chunk(b"IEND", b"")
        ),
    )
    valid_idat = zlib.compress(bytes([0, 0, 1, 0, 1, 0]))
    _expect_value_error(
        "png-dup-ihdr",
        lambda: validate_png_bytes(
            _PNG_MAGIC + _make_chunk(b"IHDR", ihdr) + _make_chunk(b"IHDR", ihdr)
            + _make_chunk(b"PLTE", plte) + _make_chunk(b"IDAT", valid_idat) + _make_chunk(b"IEND", b"")
        ),
    )
    _expect_value_error(
        "png-dup-plte",
        lambda: validate_png_bytes(
            _PNG_MAGIC + _make_chunk(b"IHDR", ihdr) + _make_chunk(b"PLTE", plte)
            + _make_chunk(b"PLTE", plte) + _make_chunk(b"IDAT", valid_idat) + _make_chunk(b"IEND", b"")
        ),
    )
    ihdr_gray = struct.pack(">IIBBBBB", 2, 2, 8, 0, 0, 0, 0)
    _expect_value_error(
        "png-plte-grayscale",
        lambda: validate_png_bytes(
            _PNG_MAGIC + _make_chunk(b"IHDR", ihdr_gray) + _make_chunk(b"PLTE", plte)
            + _make_chunk(b"IDAT", valid_idat) + _make_chunk(b"IEND", b"")
        ),
    )
    bad_crc_png = bytearray(good_png)
    bad_crc_png[-1] ^= 0xFF
    _expect_value_error("png-bad-crc", lambda: validate_png_bytes(bytes(bad_crc_png)))
    oob_pal_idat = zlib.compress(bytes([0, 0, 2, 0, 1, 0]))
    _expect_value_error(
        "png-palette-oob",
        lambda: validate_png_bytes(
            _PNG_MAGIC + _make_chunk(b"IHDR", ihdr) + _make_chunk(b"PLTE", plte)
            + _make_chunk(b"IDAT", oob_pal_idat) + _make_chunk(b"IEND", b"")
        ),
    )

    # 5. Full repository integrity negative controls on isolated copy
    with tempfile.TemporaryDirectory() as tmp:
        copy_root = os.path.join(tmp, "repo_copy")
        shutil.copytree(
            root,
            copy_root,
            symlinks=False,
            ignore=shutil.ignore_patterns(".git", "__pycache__"),
        )
        # Positive baseline on clean copy
        verify_sha256sums(copy_root)

        # Surplus file rejected
        extra = os.path.join(copy_root, "surplus.txt")
        with open(extra, "wb") as fh:
            fh.write(b"extra\n")
        _expect_value_error("repo-surplus", lambda: verify_sha256sums(copy_root))
        os.unlink(extra)

        # Symlink inside repo rejected
        sym_f = os.path.join(copy_root, "sym.txt")
        os.symlink(os.path.join(copy_root, "LICENSE"), sym_f)
        _expect_value_error("repo-symlink", lambda: verify_sha256sums(copy_root))
        os.unlink(sym_f)

        # Unreadable subtree rejected
        unreadable = os.path.join(copy_root, "paper")
        os.chmod(unreadable, 0o000)
        try:
            _expect_value_error("repo-unreadable", lambda: verify_sha256sums(copy_root))
        finally:
            os.chmod(unreadable, 0o755)

        # Tampered immutable file WITH locally refreshed SHA256SUMS STILL rejected
        readme_path = os.path.join(copy_root, "README.md")
        orig_readme = read_regular_bytes(readme_path)
        with open(readme_path, "wb") as fh:
            fh.write(orig_readme + b"tampered\n")
        new_readme_sha = hashlib.sha256(orig_readme + b"tampered\n").hexdigest()
        sums_path = os.path.join(copy_root, "SHA256SUMS")
        orig_sums = decode_strict_utf8_lf(read_regular_bytes(sums_path), label="SHA256SUMS")
        refreshed = []
        for line in split_lf_lines(orig_sums):
            if line.endswith("  README.md"):
                refreshed.append(f"{new_readme_sha}  README.md")
            else:
                refreshed.append(line)
        with open(sums_path, "wb") as fh:
            fh.write(("\n".join(refreshed) + "\n").encode("utf-8"))
        _expect_value_error("repo-refreshed-immutable", lambda: verify_sha256sums(copy_root))

    print("release_integrity selftest: PASS")


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    selftest = False
    repo_root = None
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--selftest":
            selftest = True
            i += 1
        elif arg == "--repo-root":
            require(i + 1 < len(args), "--repo-root requires a path")
            repo_root = args[i + 1]
            i += 2
        else:
            raise ValueError(f"Unknown argument: {arg!r}")
    if selftest:
        run_selftest(repo_root)
        return
    res = verify_sha256sums(resolve_repo_root(repo_root))
    print(dump_strict_json(res, indent=2))


if __name__ == "__main__":
    main()
