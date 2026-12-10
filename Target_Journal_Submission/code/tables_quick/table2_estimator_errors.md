| Dataset | Estimator | Cells | Bias | MAE | RMSE | Spearman rho | Calibration slope |
|---|---|---|---|---|---|---|---|
| Rice diversity | Random CV | 8 | 0.166 | 0.199 | 0.219 | -0.071 | -0.579 |
| Rice diversity | Importance-weighted CV | 8 | 0.135 | 0.157 | 0.183 | 0.0 | 0.371 |
| Rice diversity | Cluster CV | 8 | -0.183 | 0.183 | 0.226 | 0.167 | 0.319 |
| Rice diversity | Leave-group-out CV | 8 | -0.173 | 0.178 | 0.225 | 0.095 | -0.018 |
| Rice diversity | CD/PEV theory | 8 | -0.098 | 0.1 | 0.127 | 0.667 | 0.875 |
| Rice diversity | kNNDM-CV (proposed) | 8 | -0.042 | 0.159 | 0.181 | 0.048 | 0.187 |
| Rice diversity | Relatedness ladder (RLI) | 8 | -0.111 | 0.304 | 0.398 | 0.071 | 0.085 |
| Rice diversity | Relatedness ladder, isotonic | 8 | -0.121 | 0.311 | 0.402 | 0.071 | 0.082 |
| Rice diversity | Random CV, within-cluster r | 8 | 0.05 | 0.114 | 0.13 | 0.095 | 0.886 |
| Rice diversity | Cluster CV, within-cluster r | 8 | -0.229 | 0.229 | 0.26 | 0.071 | 0.449 |
| Rice diversity | kNNDM-CV, within-cluster r | 8 | -0.11 | 0.176 | 0.185 | 0.167 | 0.278 |
| Rice diversity | kNNDM, random assignment | 8 | 0.038 | 0.157 | 0.181 | -0.095 | -0.023 |
| Rice diversity | kNNDM, fixed q = 20 | 8 | 0.024 | 0.126 | 0.158 | -0.143 | -0.12 |
| Rice diversity | kNNDM, PC distance | 8 | -0.008 | 0.126 | 0.148 | 0.405 | 0.381 |
| Rice diversity | kNNDM, pseudo-target | 8 | -0.163 | 0.25 | 0.265 | -0.214 | 0.013 |
| Rice diversity | kNNDM, 10% of targets | 8 | -0.061 | 0.162 | 0.188 | 0.214 | 0.204 |
| Rice diversity | kNNDM, 50% of targets | 8 | -0.044 | 0.148 | 0.161 | 0.143 | 0.273 |
| Rice diversity | Null: mean of other groups | 8 | 0.0 | 0.165 | 0.181 | 0.333 | -0.106 |
| SoyNAM | Random CV | 24 | 0.256 | 0.272 | 0.358 | 0.31 | 1.189 |
| SoyNAM | Importance-weighted CV | 24 | 0.248 | 0.279 | 0.372 | -0.09 | 0.295 |
| SoyNAM | Cluster CV | 24 | -0.043 | 0.155 | 0.184 | 0.777 | 1.261 |
| SoyNAM | Leave-group-out CV | 24 | -0.061 | 0.139 | 0.164 | 0.876 | 1.576 |
| SoyNAM | CD/PEV theory | 24 | 0.271 | 0.271 | 0.343 | 0.778 | 1.492 |
| SoyNAM | kNNDM-CV (proposed) | 24 | 0.052 | 0.194 | 0.248 | 0.476 | 0.654 |
| SoyNAM | Relatedness ladder (RLI) | 24 | 0.086 | 0.191 | 0.268 | 0.543 | 0.604 |
| SoyNAM | Relatedness ladder, isotonic | 24 | 0.078 | 0.211 | 0.282 | 0.46 | 0.496 |
| SoyNAM | Random CV, within-cluster r | 24 | 0.085 | 0.15 | 0.221 | 0.567 | 1.233 |
| SoyNAM | Cluster CV, within-cluster r | 24 | -0.065 | 0.16 | 0.186 | 0.812 | 1.346 |
| SoyNAM | kNNDM-CV, within-cluster r | 24 | -0.019 | 0.162 | 0.201 | 0.663 | 1.067 |
| SoyNAM | kNNDM, random assignment | 24 | 0.204 | 0.241 | 0.331 | 0.264 | 0.733 |
| SoyNAM | kNNDM, fixed q = 20 | 24 | 0.161 | 0.217 | 0.298 | 0.305 | 0.949 |
| SoyNAM | kNNDM, PC distance | 24 | 0.154 | 0.229 | 0.291 | 0.382 | 0.632 |
| SoyNAM | kNNDM, pseudo-target | 24 | 0.036 | 0.168 | 0.224 | 0.503 | 0.905 |
| SoyNAM | kNNDM, 10% of targets | 24 | 0.056 | 0.192 | 0.246 | 0.479 | 0.709 |
| SoyNAM | kNNDM, 50% of targets | 24 | 0.058 | 0.196 | 0.249 | 0.46 | 0.663 |
| SoyNAM | Null: mean of other groups | 24 | 0.0 | 0.113 | 0.161 | 0.791 | 0.892 |
| CIMMYT wheat | Random CV | 8 | 0.195 | 0.195 | 0.213 | -0.738 | -1.166 |
| CIMMYT wheat | Importance-weighted CV | 8 | 0.165 | 0.165 | 0.178 | -0.143 | -0.536 |
| CIMMYT wheat | Cluster CV | 8 | -0.095 | 0.1 | 0.114 | 0.19 | 0.116 |
| CIMMYT wheat | Leave-group-out CV | 8 | -0.003 | 0.167 | 0.173 | -0.381 | -0.24 |
| CIMMYT wheat | CD/PEV theory | 8 | 0.24 | 0.24 | 0.261 | -0.238 | -0.406 |
| CIMMYT wheat | kNNDM-CV (proposed) | 8 | 0.144 | 0.144 | 0.16 | 0.262 | 0.33 |
| CIMMYT wheat | Relatedness ladder (RLI) | 8 | 0.093 | 0.096 | 0.129 | 0.238 | 0.058 |
| CIMMYT wheat | Relatedness ladder, isotonic | 8 | 0.097 | 0.102 | 0.132 | 0.071 | 0.098 |
| CIMMYT wheat | Random CV, within-cluster r | 8 | 0.137 | 0.137 | 0.171 | -0.738 | -0.732 |
| CIMMYT wheat | Cluster CV, within-cluster r | 8 | -0.101 | 0.109 | 0.126 | -0.31 | -0.113 |
| CIMMYT wheat | kNNDM-CV, within-cluster r | 8 | 0.069 | 0.076 | 0.103 | 0.214 | 0.309 |
| CIMMYT wheat | kNNDM, random assignment | 8 | 0.086 | 0.118 | 0.137 | 0.262 | 0.165 |
| CIMMYT wheat | kNNDM, fixed q = 20 | 8 | 0.14 | 0.14 | 0.163 | 0.238 | 0.273 |
| CIMMYT wheat | kNNDM, PC distance | 8 | 0.166 | 0.166 | 0.181 | 0.238 | 0.096 |
| CIMMYT wheat | kNNDM, pseudo-target | 8 | 0.12 | 0.12 | 0.17 | -0.524 | -0.406 |
| CIMMYT wheat | kNNDM, 10% of targets | 8 | 0.05 | 0.074 | 0.098 | 0.071 | 0.214 |
| CIMMYT wheat | kNNDM, 50% of targets | 8 | 0.131 | 0.131 | 0.152 | 0.262 | 0.331 |
| CIMMYT wheat | Null: mean of other groups | 8 | 0.0 | 0.064 | 0.072 | -0.095 | 0.138 |
