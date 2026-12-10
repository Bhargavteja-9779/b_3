| Dataset | Baseline | Cells | Groups | MAE kNNDM | MAE baseline | Rel. MAE reduction | 95% CI | Rel. reduction of median |error| | Wilcoxon p | Holm p (Wilcoxon) | Holm p (bootstrap) | Rank-biserial r | Supported (pre-registered) | Supported (strict) | Holm p (group-level Wilcoxon) | Supported (group-level) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rice diversity | Random CV | 314 | 5 | 0.227 | 0.3109 | 0.27 | [0.06, 0.41] | 0.2794 | <0.001 | <0.001 | 0.002 | 0.4335 | True | True | 0.562 | False |
| Rice diversity | Cluster CV | 314 | 5 | 0.227 | 0.2506 | 0.0943 | [-0.10, 0.32] | 0.1002 | 0.065 | 0.261 | 1.000 | 0.1343 | False | False | 1.000 | False |
| Rice diversity | Leave-group-out CV | 314 | 5 | 0.227 | 0.2484 | 0.0861 | [-0.19, 0.31] | 0.1602 | 0.033 | 0.165 | 1.000 | 0.1389 | False | False | 1.000 | False |
| Rice diversity | Importance-weighted CV | 314 | 5 | 0.227 | 0.2722 | 0.1663 | [0.04, 0.27] | 0.123 | <0.001 | <0.001 | 0.090 | 0.3076 | True | False | 1.000 | False |
| Rice diversity | CD/PEV theory | 314 | 5 | 0.227 | 0.1976 | -0.1485 | [-0.30, -0.03] | -0.1209 | 0.002 | 0.013 | 0.038 | -0.2049 | False | False | 1.000 | False |
| Rice diversity | Null: mean of other groups | 314 | 5 | 0.227 | 0.2257 | -0.0055 | [-0.20, 0.19] | 0.0271 | 1.000 | 1.000 | 0.912 | 0.0 | False | False | 1.000 | False |
| SoyNAM | Random CV | 600 | 40 | 0.1627 | 0.2739 | 0.4061 | [0.36, 0.45] | 0.5251 | <0.001 | <0.001 | 0.002 | 0.813 | True | True | <0.001 | True |
| SoyNAM | Cluster CV | 600 | 40 | 0.1627 | 0.1183 | -0.3752 | [-0.61, -0.18] | -0.2444 | <0.001 | <0.001 | 0.002 | -0.3524 | False | False | 0.003 | False |
| SoyNAM | Leave-group-out CV | 600 | 40 | 0.1627 | 0.0992 | -0.6404 | [-0.93, -0.40] | -0.5476 | <0.001 | <0.001 | 0.002 | -0.431 | False | False | <0.001 | False |
| SoyNAM | Importance-weighted CV | 600 | 40 | 0.1627 | 0.2565 | 0.3657 | [0.32, 0.41] | 0.4737 | <0.001 | <0.001 | 0.002 | 0.7544 | True | True | <0.001 | True |
| SoyNAM | CD/PEV theory | 600 | 40 | 0.1627 | 0.3671 | 0.5569 | [0.52, 0.59] | 0.6464 | <0.001 | <0.001 | 0.002 | 0.9553 | True | True | <0.001 | True |
| SoyNAM | Null: mean of other groups | 600 | 40 | 0.1627 | 0.0946 | -0.7191 | [-1.00, -0.49] | -0.679 | <0.001 | <0.001 | <0.001 | -0.5233 | False | False | <0.001 | False |
| CIMMYT wheat | Random CV | 40 | 6 | 0.1733 | 0.2012 | 0.1388 | [0.02, 0.27] | 0.3155 | 0.017 | 0.103 | 0.002 | 0.4293 | False | False | 0.312 | False |
| CIMMYT wheat | Cluster CV | 40 | 6 | 0.1733 | 0.1586 | -0.0928 | [-0.46, 0.16] | 0.0676 | 0.480 | 0.959 | 1.000 | -0.1351 | False | False | 1.000 | False |
| CIMMYT wheat | Leave-group-out CV | 40 | 6 | 0.1733 | 0.1612 | -0.075 | [-0.43, 0.21] | 0.1491 | 0.666 | 0.959 | 1.000 | -0.0805 | False | False | 1.000 | False |
| CIMMYT wheat | Importance-weighted CV | 40 | 6 | 0.1733 | 0.1864 | 0.0704 | [-0.03, 0.18] | 0.2284 | 0.283 | 0.848 | 1.000 | 0.1976 | False | False | 1.000 | False |
| CIMMYT wheat | CD/PEV theory | 40 | 6 | 0.1733 | 0.2345 | 0.261 | [0.04, 0.45] | 0.4701 | 0.002 | 0.013 | 0.160 | 0.5561 | True | False | 1.000 | False |
| CIMMYT wheat | Null: mean of other groups | 40 | 6 | 0.1733 | 0.1243 | -0.3942 | [-0.63, -0.15] | -0.052 | 0.015 | 0.029 | <0.001 | -0.439 | False | False | 0.125 | False |
