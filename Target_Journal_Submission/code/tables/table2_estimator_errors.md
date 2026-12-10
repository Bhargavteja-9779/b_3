| Dataset | Estimator | Cells | Bias | MAE | RMSE | Spearman rho | Calibration slope |
|---|---|---|---|---|---|---|---|
| Rice diversity | Random CV | 314 | 0.284 | 0.311 | 0.384 | 0.359 | 0.626 |
| Rice diversity | Importance-weighted CV | 314 | 0.232 | 0.272 | 0.341 | 0.408 | 0.724 |
| Rice diversity | Cluster CV | 314 | -0.115 | 0.251 | 0.303 | 0.194 | 0.375 |
| Rice diversity | Leave-group-out CV | 314 | -0.093 | 0.248 | 0.296 | 0.226 | 0.367 |
| Rice diversity | CD/PEV theory | 314 | 0.097 | 0.198 | 0.244 | 0.569 | 0.927 |
| Rice diversity | kNNDM-CV (proposed) | 314 | 0.088 | 0.227 | 0.279 | 0.367 | 0.54 |
| Rice diversity | Relatedness ladder (RLI) | 314 | 0.043 | 0.257 | 0.323 | 0.417 | 0.365 |
| Rice diversity | Relatedness ladder, isotonic | 314 | 0.041 | 0.265 | 0.33 | 0.383 | 0.345 |
| Rice diversity | Random CV, within-cluster r | 314 | 0.112 | 0.224 | 0.278 | 0.357 | 0.779 |
| Rice diversity | Cluster CV, within-cluster r | 314 | -0.131 | 0.252 | 0.302 | 0.221 | 0.467 |
| Rice diversity | kNNDM-CV, within-cluster r | 314 | -0.041 | 0.224 | 0.264 | 0.289 | 0.624 |
| Rice diversity | kNNDM, random assignment | 311 | 0.123 | 0.27 | 0.332 | 0.187 | 0.249 |
| Rice diversity | kNNDM, fixed q = 20 | 311 | 0.098 | 0.248 | 0.297 | 0.289 | 0.431 |
| Rice diversity | kNNDM, PC distance | 311 | 0.106 | 0.222 | 0.272 | 0.475 | 0.605 |
| Rice diversity | kNNDM, pseudo-target | 311 | -0.016 | 0.251 | 0.312 | 0.191 | 0.248 |
| Rice diversity | kNNDM, 10% of targets | 311 | 0.065 | 0.231 | 0.286 | 0.341 | 0.452 |
| Rice diversity | kNNDM, 50% of targets | 311 | 0.088 | 0.235 | 0.288 | 0.358 | 0.477 |
| Rice diversity | Null: mean of other groups | 314 | 0.0 | 0.226 | 0.272 | 0.304 | 0.487 |
| SoyNAM | Random CV | 600 | 0.272 | 0.274 | 0.324 | 0.353 | 1.133 |
| SoyNAM | Importance-weighted CV | 600 | 0.251 | 0.256 | 0.31 | 0.319 | 0.781 |
| SoyNAM | Cluster CV | 600 | -0.019 | 0.118 | 0.148 | 0.649 | 0.947 |
| SoyNAM | Leave-group-out CV | 600 | -0.02 | 0.099 | 0.129 | 0.742 | 0.925 |
| SoyNAM | CD/PEV theory | 600 | 0.367 | 0.367 | 0.407 | 0.308 | 0.713 |
| SoyNAM | kNNDM-CV (proposed) | 600 | 0.114 | 0.163 | 0.21 | 0.47 | 0.6 |
| SoyNAM | Relatedness ladder (RLI) | 600 | 0.113 | 0.154 | 0.197 | 0.576 | 0.732 |
| SoyNAM | Relatedness ladder, isotonic | 600 | 0.12 | 0.168 | 0.218 | 0.46 | 0.549 |
| SoyNAM | Random CV, within-cluster r | 600 | 0.141 | 0.163 | 0.201 | 0.707 | 1.2 |
| SoyNAM | Cluster CV, within-cluster r | 600 | -0.031 | 0.116 | 0.147 | 0.663 | 0.95 |
| SoyNAM | kNNDM-CV, within-cluster r | 600 | 0.049 | 0.119 | 0.15 | 0.683 | 0.919 |
| SoyNAM | kNNDM, random assignment | 600 | 0.2 | 0.221 | 0.274 | 0.286 | 0.536 |
| SoyNAM | kNNDM, fixed q = 20 | 600 | 0.167 | 0.191 | 0.24 | 0.43 | 0.774 |
| SoyNAM | kNNDM, PC distance | 600 | 0.198 | 0.218 | 0.273 | 0.356 | 0.516 |
| SoyNAM | kNNDM, pseudo-target | 600 | 0.07 | 0.145 | 0.188 | 0.477 | 0.623 |
| SoyNAM | kNNDM, 10% of targets | 600 | 0.119 | 0.167 | 0.215 | 0.459 | 0.577 |
| SoyNAM | kNNDM, 50% of targets | 600 | 0.122 | 0.173 | 0.219 | 0.44 | 0.552 |
| SoyNAM | Null: mean of other groups | 600 | 0.0 | 0.095 | 0.122 | 0.724 | 0.983 |
| CIMMYT wheat | Random CV | 40 | 0.186 | 0.201 | 0.243 | -0.093 | 0.033 |
| CIMMYT wheat | Importance-weighted CV | 40 | 0.17 | 0.186 | 0.227 | 0.098 | 0.258 |
| CIMMYT wheat | Cluster CV | 40 | -0.101 | 0.159 | 0.208 | -0.127 | -0.372 |
| CIMMYT wheat | Leave-group-out CV | 40 | -0.086 | 0.161 | 0.19 | -0.186 | 0.072 |
| CIMMYT wheat | CD/PEV theory | 40 | 0.225 | 0.234 | 0.267 | 0.167 | 0.55 |
| CIMMYT wheat | kNNDM-CV (proposed) | 40 | 0.111 | 0.173 | 0.212 | 0.085 | 0.083 |
| CIMMYT wheat | Relatedness ladder (RLI) | 40 | 0.092 | 0.141 | 0.196 | -0.029 | 0.108 |
| CIMMYT wheat | Relatedness ladder, isotonic | 40 | 0.097 | 0.137 | 0.194 | 0.064 | 0.175 |
| CIMMYT wheat | Random CV, within-cluster r | 40 | 0.125 | 0.147 | 0.199 | -0.019 | 0.093 |
| CIMMYT wheat | Cluster CV, within-cluster r | 40 | -0.112 | 0.165 | 0.207 | -0.087 | -0.28 |
| CIMMYT wheat | kNNDM-CV, within-cluster r | 40 | 0.043 | 0.139 | 0.182 | 0.123 | 0.102 |
| CIMMYT wheat | kNNDM, random assignment | 40 | 0.035 | 0.144 | 0.192 | -0.111 | -0.219 |
| CIMMYT wheat | kNNDM, fixed q = 20 | 40 | 0.105 | 0.169 | 0.219 | 0.056 | -0.013 |
| CIMMYT wheat | kNNDM, PC distance | 40 | 0.142 | 0.18 | 0.22 | 0.037 | 0.017 |
| CIMMYT wheat | kNNDM, pseudo-target | 40 | 0.093 | 0.166 | 0.216 | -0.116 | -0.153 |
| CIMMYT wheat | kNNDM, 10% of targets | 40 | 0.083 | 0.157 | 0.209 | -0.103 | -0.07 |
| CIMMYT wheat | kNNDM, 50% of targets | 40 | 0.114 | 0.173 | 0.214 | 0.029 | 0.041 |
| CIMMYT wheat | Null: mean of other groups | 40 | 0.0 | 0.124 | 0.152 | 0.105 | 0.358 |
