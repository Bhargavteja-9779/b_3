| Dataset | Baseline | Cells | Groups | MAE kNNDM | MAE baseline | Rel. MAE reduction | 95% CI | Rel. reduction of median |error| | Wilcoxon p | Holm p (Wilcoxon) | Holm p (bootstrap) | Rank-biserial r | Supported (pre-registered) | Supported (strict) | Holm p (group-level Wilcoxon) | Supported (group-level) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rice diversity | Random CV | 314 | 5 | 0.227 | 0.3109 | 0.27 | [0.06, 0.41] | 0.2794 | 0.0 | 0.0 | 0.0015 | 0.4335 | True | True | 0.5625 | False |
| Rice diversity | Cluster CV | 314 | 5 | 0.227 | 0.2506 | 0.0943 | [-0.10, 0.32] | 0.1002 | 0.0652 | 0.2608 | 1.0 | 0.1343 | False | False | 1.0 | False |
| Rice diversity | Leave-group-out CV | 314 | 5 | 0.227 | 0.2484 | 0.0861 | [-0.19, 0.31] | 0.1602 | 0.0329 | 0.1646 | 1.0 | 0.1389 | False | False | 1.0 | False |
| Rice diversity | Importance-weighted CV | 314 | 5 | 0.227 | 0.2722 | 0.1663 | [0.04, 0.27] | 0.123 | 0.0 | 0.0 | 0.0896 | 0.3076 | True | False | 1.0 | False |
| Rice diversity | CD/PEV theory | 314 | 5 | 0.227 | 0.1976 | -0.1485 | [-0.30, -0.03] | -0.1209 | 0.0016 | 0.0132 | 0.0384 | -0.2049 | False | False | 1.0 | False |
| Rice diversity | Null: mean of other groups | 314 | 5 | 0.227 | 0.2257 | -0.0055 | [-0.20, 0.19] | 0.0271 | 0.9998 | 0.9998 | 0.912 | 0.0 | False | False | 1.0 | False |
| SoyNAM | Random CV | 600 | 40 | 0.1627 | 0.2739 | 0.4061 | [0.36, 0.45] | 0.5251 | 0.0 | 0.0 | 0.0015 | 0.813 | True | True | 0.0 | True |
| SoyNAM | Cluster CV | 600 | 40 | 0.1627 | 0.1183 | -0.3752 | [-0.61, -0.18] | -0.2444 | 0.0 | 0.0 | 0.0015 | -0.3524 | False | False | 0.0027 | False |
| SoyNAM | Leave-group-out CV | 600 | 40 | 0.1627 | 0.0992 | -0.6404 | [-0.93, -0.40] | -0.5476 | 0.0 | 0.0 | 0.0015 | -0.431 | False | False | 0.0 | False |
| SoyNAM | Importance-weighted CV | 600 | 40 | 0.1627 | 0.2565 | 0.3657 | [0.32, 0.41] | 0.4737 | 0.0 | 0.0 | 0.0015 | 0.7544 | True | True | 0.0 | True |
| SoyNAM | CD/PEV theory | 600 | 40 | 0.1627 | 0.3671 | 0.5569 | [0.52, 0.59] | 0.6464 | 0.0 | 0.0 | 0.0015 | 0.9553 | True | True | 0.0 | True |
| SoyNAM | Null: mean of other groups | 600 | 40 | 0.1627 | 0.0946 | -0.7191 | [-1.00, -0.49] | -0.679 | 0.0 | 0.0 | 0.0003 | -0.5233 | False | False | 0.0 | False |
| CIMMYT wheat | Random CV | 40 | 6 | 0.1733 | 0.2012 | 0.1388 | [0.02, 0.27] | 0.3155 | 0.0172 | 0.1029 | 0.0015 | 0.4293 | False | False | 0.3125 | False |
| CIMMYT wheat | Cluster CV | 40 | 6 | 0.1733 | 0.1586 | -0.0928 | [-0.46, 0.16] | 0.0676 | 0.4796 | 0.9592 | 1.0 | -0.1351 | False | False | 1.0 | False |
| CIMMYT wheat | Leave-group-out CV | 40 | 6 | 0.1733 | 0.1612 | -0.075 | [-0.43, 0.21] | 0.1491 | 0.6656 | 0.9592 | 1.0 | -0.0805 | False | False | 1.0 | False |
| CIMMYT wheat | Importance-weighted CV | 40 | 6 | 0.1733 | 0.1864 | 0.0704 | [-0.03, 0.18] | 0.2284 | 0.2826 | 0.8478 | 1.0 | 0.1976 | False | False | 1.0 | False |
| CIMMYT wheat | CD/PEV theory | 40 | 6 | 0.1733 | 0.2345 | 0.261 | [0.04, 0.45] | 0.4701 | 0.0017 | 0.0132 | 0.1596 | 0.5561 | True | False | 1.0 | False |
| CIMMYT wheat | Null: mean of other groups | 40 | 6 | 0.1733 | 0.1243 | -0.3942 | [-0.63, -0.15] | -0.052 | 0.0147 | 0.0294 | 0.0003 | -0.439 | False | False | 0.125 | False |
| Rice diversity | Random CV | 314 | 5 | 0.2566 | 0.3109 | 0.1746 | [-0.05, 0.37] | 0.2219 | 0.0007 | 0.011 | 1.0 | 0.2199 | True | False | 1.0 | False |
| Rice diversity | Importance-weighted CV | 314 | 5 | 0.2566 | 0.2722 | 0.0574 | [-0.08, 0.23] | 0.053 | 0.2138 | 1.0 | 1.0 | 0.0809 | False | False | 1.0 | False |
| Rice diversity | Cluster CV | 314 | 5 | 0.2566 | 0.2506 | -0.024 | [-0.28, 0.28] | 0.0285 | 0.7418 | 1.0 | 1.0 | 0.0215 | False | False | 1.0 | False |
| Rice diversity | Leave-group-out CV | 314 | 5 | 0.2566 | 0.2484 | -0.0332 | [-0.38, 0.29] | 0.0933 | 0.6191 | 1.0 | 1.0 | 0.0324 | False | False | 1.0 | False |
| Rice diversity | CD/PEV theory | 314 | 5 | 0.2566 | 0.1976 | -0.2986 | [-0.60, -0.04] | -0.2103 | 0.0 | 0.001 | 0.2976 | -0.2656 | False | False | 1.0 | False |
| Rice diversity | kNNDM-CV (proposed) | 314 | 5 | 0.2566 | 0.227 | -0.1306 | [-0.26, 0.00] | -0.0797 | 0.0209 | 0.251 | 0.795 | -0.1504 | False | False | 1.0 | False |
| SoyNAM | Random CV | 600 | 40 | 0.1542 | 0.2739 | 0.437 | [0.38, 0.49] | 0.5183 | 0.0 | 0.0 | 0.0036 | 0.7893 | True | True | 0.0 | True |
| SoyNAM | Importance-weighted CV | 600 | 40 | 0.1542 | 0.2565 | 0.3987 | [0.34, 0.45] | 0.4662 | 0.0 | 0.0 | 0.0036 | 0.7467 | True | True | 0.0 | True |
| SoyNAM | Cluster CV | 600 | 40 | 0.1542 | 0.1183 | -0.3038 | [-0.50, -0.13] | -0.2621 | 0.0 | 0.0 | 0.005 | -0.2761 | False | False | 0.0204 | False |
| SoyNAM | Leave-group-out CV | 600 | 40 | 0.1542 | 0.0992 | -0.5552 | [-0.77, -0.37] | -0.5695 | 0.0 | 0.0 | 0.0036 | -0.4299 | False | False | 0.0 | False |
| SoyNAM | CD/PEV theory | 600 | 40 | 0.1542 | 0.3671 | 0.5799 | [0.54, 0.62] | 0.6414 | 0.0 | 0.0 | 0.0036 | 0.9524 | True | True | 0.0 | True |
| SoyNAM | kNNDM-CV (proposed) | 600 | 40 | 0.1542 | 0.1627 | 0.0519 | [-0.02, 0.11] | -0.0142 | 0.0 | 0.0001 | 1.0 | 0.2222 | False | False | 0.2339 | False |
| CIMMYT wheat | Random CV | 40 | 6 | 0.1406 | 0.2012 | 0.3013 | [0.11, 0.50] | 0.5171 | 0.0003 | 0.0053 | 0.005 | 0.6341 | True | True | 1.0 | False |
| CIMMYT wheat | Importance-weighted CV | 40 | 6 | 0.1406 | 0.1864 | 0.2457 | [0.07, 0.43] | 0.4557 | 0.0006 | 0.0097 | 0.0462 | 0.6024 | True | True | 1.0 | False |
| CIMMYT wheat | Cluster CV | 40 | 6 | 0.1406 | 0.1586 | 0.1133 | [-0.17, 0.35] | 0.3423 | 0.5448 | 1.0 | 1.0 | 0.1122 | False | False | 1.0 | False |
| CIMMYT wheat | Leave-group-out CV | 40 | 6 | 0.1406 | 0.1612 | 0.1277 | [-0.31, 0.47] | 0.3998 | 0.4598 | 1.0 | 1.0 | 0.1366 | False | False | 1.0 | False |
| CIMMYT wheat | CD/PEV theory | 40 | 6 | 0.1406 | 0.2345 | 0.4004 | [0.12, 0.62] | 0.6262 | 0.0 | 0.0006 | 0.2016 | 0.722 | True | False | 1.0 | False |
| CIMMYT wheat | kNNDM-CV (proposed) | 40 | 6 | 0.1406 | 0.1733 | 0.1886 | [0.05, 0.34] | 0.2946 | 0.0012 | 0.0163 | 0.057 | 0.5732 | True | False | 1.0 | False |
| Rice diversity | Random CV | 314 | 5 | 0.2645 | 0.3109 | 0.1492 | [-0.09, 0.35] | 0.1429 | 0.0057 | 0.0746 | 1.0 | 0.1799 | False | False | 1.0 | False |
| Rice diversity | Importance-weighted CV | 314 | 5 | 0.2645 | 0.2722 | 0.0284 | [-0.11, 0.20] | -0.0431 | 0.6047 | 1.0 | 1.0 | 0.0337 | False | False | 1.0 | False |
| Rice diversity | Cluster CV | 314 | 5 | 0.2645 | 0.2506 | -0.0555 | [-0.30, 0.23] | -0.0702 | 0.9137 | 1.0 | 1.0 | -0.0071 | False | False | 1.0 | False |
| Rice diversity | Leave-group-out CV | 314 | 5 | 0.2645 | 0.2484 | -0.065 | [-0.40, 0.24] | 0.0012 | 0.9755 | 1.0 | 1.0 | -0.002 | False | False | 1.0 | False |
| Rice diversity | CD/PEV theory | 314 | 5 | 0.2645 | 0.1976 | -0.3385 | [-0.61, -0.10] | -0.3332 | 0.0 | 0.0001 | 0.0036 | -0.3074 | False | False | 1.0 | False |
| Rice diversity | kNNDM-CV (proposed) | 314 | 5 | 0.2645 | 0.227 | -0.1654 | [-0.29, -0.06] | -0.1894 | 0.0002 | 0.0046 | 0.023 | -0.24 | False | False | 1.0 | False |
| SoyNAM | Random CV | 600 | 40 | 0.168 | 0.2739 | 0.3867 | [0.32, 0.44] | 0.5187 | 0.0 | 0.0 | 0.0036 | 0.7352 | True | True | 0.0 | True |
| SoyNAM | Importance-weighted CV | 600 | 40 | 0.168 | 0.2565 | 0.345 | [0.28, 0.40] | 0.4666 | 0.0 | 0.0 | 0.0036 | 0.6562 | True | True | 0.0 | True |
| SoyNAM | Cluster CV | 600 | 40 | 0.168 | 0.1183 | -0.4202 | [-0.65, -0.23] | -0.2612 | 0.0 | 0.0 | 0.0036 | -0.3216 | False | False | 0.0005 | False |
| SoyNAM | Leave-group-out CV | 600 | 40 | 0.168 | 0.0992 | -0.6941 | [-0.96, -0.48] | -0.5684 | 0.0 | 0.0 | 0.0036 | -0.4792 | False | False | 0.0 | False |
| SoyNAM | CD/PEV theory | 600 | 40 | 0.168 | 0.3671 | 0.5424 | [0.49, 0.59] | 0.6416 | 0.0 | 0.0 | 0.0036 | 0.9281 | True | True | 0.0 | True |
| SoyNAM | kNNDM-CV (proposed) | 600 | 40 | 0.168 | 0.1627 | -0.0327 | [-0.10, 0.03] | -0.0135 | 0.2725 | 1.0 | 1.0 | -0.0517 | False | False | 1.0 | False |
| CIMMYT wheat | Random CV | 40 | 6 | 0.1366 | 0.2012 | 0.3213 | [0.12, 0.53] | 0.4872 | 0.0002 | 0.0036 | 0.0036 | 0.6537 | True | True | 1.0 | False |
| CIMMYT wheat | Importance-weighted CV | 40 | 6 | 0.1366 | 0.1864 | 0.2674 | [0.09, 0.46] | 0.422 | 0.0005 | 0.0086 | 0.0396 | 0.6098 | True | True | 1.0 | False |
| CIMMYT wheat | Cluster CV | 40 | 6 | 0.1366 | 0.1586 | 0.1388 | [-0.14, 0.39] | 0.3015 | 0.428 | 1.0 | 1.0 | 0.1463 | False | False | 1.0 | False |
| CIMMYT wheat | Leave-group-out CV | 40 | 6 | 0.1366 | 0.1612 | 0.1527 | [-0.29, 0.50] | 0.3626 | 0.3754 | 1.0 | 1.0 | 0.1634 | False | False | 1.0 | False |
| CIMMYT wheat | CD/PEV theory | 40 | 6 | 0.1366 | 0.2345 | 0.4176 | [0.12, 0.65] | 0.6031 | 0.0 | 0.0005 | 0.2016 | 0.7244 | True | False | 1.0 | False |
| CIMMYT wheat | kNNDM-CV (proposed) | 40 | 6 | 0.1366 | 0.1733 | 0.2119 | [0.07, 0.37] | 0.2509 | 0.0003 | 0.0061 | 0.048 | 0.6268 | True | True | 1.0 | False |
