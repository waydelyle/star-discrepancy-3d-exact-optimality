| N | verified D (rounded) | published 3D baseline | reduction |
|---:|---:|:---|---:|
| 8 | 0.187500000000 | 0.1875 (Clement et al. (CDKP, arXiv:2311.17463, Table 5)) | control |
| 9 | 0.172839506173 | 0.1758 (OpenEvolve repository README (commit 2d584ac)) | 1.68% |
| 10 | 0.160000000000 | 0.1637 (OpenEvolve repository README (commit 2d584ac)) | 2.26% |
| 11 | 0.145784453406 | 0.1529 (OpenEvolve repository README (commit 2d584ac)) | 4.65% |
| 12 | 0.137964682461 | 0.1440 (OpenEvolve repository README (commit 2d584ac)) | 4.19% |
| 13 | 0.129480712165 | 0.1335 (OpenEvolve repository README (commit 2d584ac)) | 3.01% |
| 16 | 0.109736954929 | 0.1207 (OpenEvolve repository README (commit 2d584ac)) | 9.08% |
| 20 | 0.091868032158 | 0.1202 (Kronecker 2026 Table 1 / CDP 2022 Table 11 (arXiv:2604.00786; arXiv:2101.07881)) | 23.57% |
| 25 | 0.076595744681 | 0.08335 (PNAS 2025 Table 2 (doi:10.1073/pnas.2424464122)) | 8.10% |
| 32 | 0.062826283650 | 0.07085 (PNAS 2025 Table 2 (doi:10.1073/pnas.2424464122)) | 11.32% |
| 40 | 0.052721524921 | 0.05988 (PNAS 2025 Table 2 (doi:10.1073/pnas.2424464122)) | 11.95% |
| 50 | 0.044157699193 | 0.04979 (PNAS 2025 Table 2 (doi:10.1073/pnas.2424464122)) | 11.31% |
| 64 | 0.036077186988 | none located | n/a |
| 100 | 0.025321386762 | 0.03740 (Table 4 of arXiv:2511.10496 / Kronecker 2026 Table 1) | 32.30% |

| N | exact verified discrepancy | witness |
|---:|:---|:---|
| 8 | `3/16` | `witnesses/N008.json` |
| 9 | `14/81` | `witnesses/N009.json` |
| 10 | `4/25` | `witnesses/N010.json` |
| 11 | `100226811716924349681063206328203704773/687500000000000000000000000000000000000` | `witnesses/N011.txt` |
| 12 | `82778809476429553086100426835472862103/600000000000000000000000000000000000000` | `witnesses/N012.txt` |
| 13 | `420812314535027311189422012519715913367/3250000000000000000000000000000000000000` | `witnesses/N013.txt` |
| 16 | `137171193660953355450101713798988999/1250000000000000000000000000000000000` | `witnesses/N016.txt` |
| 20 | `367472128632491829383374443233904687/4000000000000000000000000000000000000` | `witnesses/N020.txt` |
| 25 | `18/235` | `witnesses/N025.json` |
| 32 | `628262836495285033520433394039179409/10000000000000000000000000000000000000` | `witnesses/N032.txt` |
| 40 | `329509530754398278075750785450905749/6250000000000000000000000000000000000` | `witnesses/N040.txt` |
| 50 | `1103942479826037607083440534212754501/25000000000000000000000000000000000000` | `witnesses/N050.txt` |
| 64 | `4509648373525639956348871099561678609/125000000000000000000000000000000000000` | `witnesses/N064.txt` |
| 100 | `63303466906218985869582442368157209/2500000000000000000000000000000000000` | `witnesses/N100.txt` |

| N | defining equation at the fixed-order optimum | certified lower value | witness minus lower |
|---:|:---|---:|---:|
| 8 | `C_5 = O_2` | 3/16 | 0 (exact) |
| 9 | `C_6^2 = O_2 O_4` | 14/81 | 0 (exact) |
| 10 | `C_4 C_7 = O_2^2` | 4/25 | 0 (exact) |
| 11 | `C_7^3 = O_2 O_5^2` | 0.145784453406385 | 5.014e-14 |
| 12 | `C_6 C_7 C_8 = O_2 O_3 O_7` | 0.137964682460683 | 3.285e-14 |
| 13 | `C_7 C_8 C_9 = O_2 O_6 O_7` | 0.129480712164598 | 2.543e-14 |
| 16 | `C_8^2 C_11^2 = O_5 O_7^3 O_10` | 0.109736954928720 | 4.229e-14 |
| 20 | `C_6 C_8 C_10 C_13 C_14^2 = O_4 O_6 O_7^2 O_8^2` | 0.091868032158027 | 9.613e-14 |
| 25 | `C_10 C_18 = O_9 O_10` | 18/235 | 0 (exact) |
| 32 | `C_11 C_13 C_15 C_18 C_21 C_22^2 C_23 C_24 = O_11^2 O_12^2 O_14^2 O_16^2 O_24` | 0.062826283649464 | 6.401e-14 |
| 40 | `C_10^2 C_12^3 C_14^2 C_16^2 C_22^3 C_23 C_24^3 C_27 C_29^3 = O_8^5 O_10 O_12^3 O_15^2 O_17^4 O_20^3 O_28^2` | 0.052721524920668 | 3.550e-14 |
| 50 | `C_17 C_19^3 C_20 C_21 C_22^2 C_24^4 C_26 C_28 C_30^4 C_32 C_35 = O_8 O_14^3 O_15^2 O_16 O_17^3 O_18 O_22 O_23 O_24 O_25 O_29 O_32 O_34^3` | 0.044157699192989 | 5.236e-14 |
| 64 | `C_17 C_19^2 C_21^11 C_23^2 C_24 C_25^2 C_27^5 C_28^6 C_35 C_38^4 C_39^4 C_49^6 C_54^7 = O_8 O_16^2 O_17^4 O_20^5 O_22^6 O_23^3 O_24^2 O_26^2 O_29 O_31^7 O_34^13 O_37^6` | 0.036077186988151 | 5.362e-14 |
| 100 | `C_15^4 C_20^25 C_23^29 C_31^8 C_32 C_35^11 C_37^85 C_38^24 C_40^53 C_41^15 C_43^3 C_44^9 C_45^82 C_55^77 C_57^14 C_61 C_62^23 C_68^44 C_69^9 C_74^25 C_77^9 C_81^3 = O_19^3 O_21^8 O_22^24 O_24^42 O_25^24 O_27^81 O_28^26 O_30^15 O_31^9 O_33 O_37^3 O_38^9 O_39^28 O_42^9 O_48^67 O_51^25 O_55^62 O_58^39 O_61^51 O_69^10 O_70^14 O_78^28` | 0.025321386762398 | 8.945e-14 |

| N | operator | events | best D |
|---:|:---|---:|---:|
| 8 | root_imported_witness | 1 | 0.1875000000 |
| 9 | root_imported_witness | 2 | 0.1728395062 |
| 10 | root_imported_witness | 1 | 0.1600000000 |
| 11 | root_imported_witness | 1 | 0.1457844534 |
| 11 | log_lp_minimax_polish | 1 | 0.1457844534 |
| 12 | root_imported_witness | 2 | 0.1379646825 |
| 12 | log_lp_minimax_polish | 1 | 0.1379646825 |
| 13 | root_imported_witness | 1 | 0.1294807122 |
| 13 | nonlocal_rank_order_swap_and_cycle:ordls | 2 | 0.1294807122 |
| 13 | algebraic_lattice_halton_sobol_korobov_perturbation | 1 | 0.1954422645 |
| 13 | log_lp_minimax_polish | 1 | 0.1294807122 |
| 16 | root_imported_witness | 1 | 0.1100226492 |
| 16 | nonlocal_rank_order_swap_and_cycle:anneal | 2 | 0.1145812913 |
| 16 | log_lp_minimax_polish | 3 | 0.1097369549 |
| 16 | algebraic_lattice_halton_sobol_korobov_perturbation | 4 | 0.1618383417 |
| 16 | nonlocal_rank_order_swap_and_cycle:ordls | 14 | 0.1097369549 |
| 16 | root_random_order | 2 | 0.2060241699 |
| 20 | root_imported_witness | 9 | 0.0918680322 |
| 20 | algebraic_lattice_halton_sobol_korobov_perturbation | 7 | 0.1371484706 |
| 20 | nonlocal_rank_order_swap_and_cycle:ordls | 24 | 0.0918680322 |
| 20 | nonlocal_rank_order_swap_and_cycle:anneal | 4 | 0.0951720747 |
| 20 | log_lp_minimax_polish | 6 | 0.0918680322 |
| 20 | root_random_order | 2 | 0.1496718750 |
| 25 | root_imported_witness | 13 | 0.0765957447 |
| 25 | algebraic_lattice_halton_sobol_korobov_perturbation | 8 | 0.1112592920 |
| 25 | nonlocal_rank_order_swap_and_cycle:ordls | 23 | 0.0765957447 |
| 25 | nonlocal_rank_order_swap_and_cycle:anneal | 10 | 0.0780955553 |
| 25 | log_lp_minimax_polish | 10 | 0.0772413793 |
| 25 | root_random_order | 4 | 0.1709680000 |
| 32 | root_imported_witness | 16 | 0.0628262836 |
| 32 | nonlocal_rank_order_swap_and_cycle:ordls | 24 | 0.0628262836 |
| 32 | root_random_order | 3 | 0.1251792908 |
| 32 | nonlocal_rank_order_swap_and_cycle:anneal | 5 | 0.0653245151 |
| 32 | log_lp_minimax_polish | 7 | 0.0628262836 |
| 32 | algebraic_lattice_halton_sobol_korobov_perturbation | 5 | 0.0992774140 |
| 40 | root_imported_witness | 9 | 0.0529910729 |
| 40 | algebraic_lattice_halton_sobol_korobov_perturbation | 2 | 0.0881651858 |
| 40 | nonlocal_rank_order_swap_and_cycle:ordls | 14 | 0.0527215249 |
| 40 | root_random_order | 2 | 0.1198496094 |
| 40 | nonlocal_rank_order_swap_and_cycle:anneal | 2 | 0.0540728430 |
| 40 | log_lp_minimax_polish | 4 | 0.0527215249 |
| 50 | root_imported_witness | 7 | 0.0444920754 |
| 50 | nonlocal_rank_order_swap_and_cycle:ordls | 13 | 0.0441576992 |
| 50 | algebraic_lattice_halton_sobol_korobov_perturbation | 1 | 0.0748956637 |
| 50 | nonlocal_rank_order_swap_and_cycle:anneal | 1 | 0.0463099191 |
| 50 | log_lp_minimax_polish | 3 | 0.0441576992 |
| 64 | root_imported_witness | 7 | 0.0362506735 |
| 64 | nonlocal_rank_order_swap_and_cycle:ordls | 11 | 0.0360771870 |
| 64 | log_lp_minimax_polish | 1 | 0.0360771870 |
| 100 | root_imported_witness | 5 | 0.0253947660 |
| 100 | nonlocal_rank_order_swap_and_cycle:ordls | 9 | 0.0253213868 |
| 100 | log_lp_minimax_polish | 2 | 0.0253213868 |

retained {'8': 1, '9': 2, '10': 1, '11': 2, '12': 3, '13': 5, '16': 19, '20': 16, '25': 12, '32': 18, '40': 16, '50': 15, '64': 13, '100': 14} ledger 313
