| Dataset | Model | Estimator | Cells | Bias | MAE | RMSE | Spearman rho |
|---|---|---|---|---|---|---|---|
| Rice diversity | lightgbm | Random CV | 15 | 0.373 | 0.384 | 0.46 | -0.068 |
| Rice diversity | lightgbm | Importance-weighted CV | 15 | 0.219 | 0.292 | 0.328 | 0.207 |
| Rice diversity | lightgbm | Cluster CV | 15 | -0.092 | 0.261 | 0.33 | -0.382 |
| Rice diversity | lightgbm | Leave-group-out CV | 15 | -0.033 | 0.238 | 0.301 | -0.439 |
| Rice diversity | lightgbm | kNNDM-CV (proposed) | 15 | 0.039 | 0.262 | 0.303 | -0.014 |
| Rice diversity | lightgbm | Null: mean of other groups | 15 | 0.0 | 0.254 | 0.306 | -0.904 |
| Rice diversity | mlp | Random CV | 15 | 0.094 | 0.201 | 0.256 | 0.114 |
| Rice diversity | mlp | Importance-weighted CV | 15 | 0.064 | 0.19 | 0.237 | 0.339 |
| Rice diversity | mlp | Cluster CV | 15 | -0.067 | 0.183 | 0.27 | -0.096 |
| Rice diversity | mlp | Leave-group-out CV | 15 | -0.068 | 0.167 | 0.236 | 0.282 |
| Rice diversity | mlp | kNNDM-CV (proposed) | 15 | 0.028 | 0.21 | 0.258 | -0.261 |
| Rice diversity | mlp | Null: mean of other groups | 15 | -0.0 | 0.208 | 0.274 | -0.461 |
| Rice diversity | rkhs | Random CV | 15 | 0.331 | 0.377 | 0.452 | -0.268 |
| Rice diversity | rkhs | Importance-weighted CV | 15 | 0.241 | 0.315 | 0.368 | -0.079 |
| Rice diversity | rkhs | Cluster CV | 15 | -0.069 | 0.279 | 0.338 | -0.432 |
| Rice diversity | rkhs | Leave-group-out CV | 15 | -0.041 | 0.307 | 0.367 | -0.707 |
| Rice diversity | rkhs | kNNDM-CV (proposed) | 15 | 0.058 | 0.258 | 0.284 | 0.139 |
| Rice diversity | rkhs | Null: mean of other groups | 15 | -0.0 | 0.272 | 0.325 | -0.625 |
| SoyNAM | lightgbm | Random CV | 40 | 0.326 | 0.326 | 0.387 | -0.088 |
| SoyNAM | lightgbm | Importance-weighted CV | 40 | 0.3 | 0.301 | 0.381 | -0.15 |
| SoyNAM | lightgbm | Cluster CV | 40 | 0.018 | 0.135 | 0.168 | 0.531 |
| SoyNAM | lightgbm | Leave-group-out CV | 40 | -0.002 | 0.107 | 0.14 | 0.621 |
| SoyNAM | lightgbm | kNNDM-CV (proposed) | 40 | 0.07 | 0.166 | 0.217 | 0.353 |
| SoyNAM | lightgbm | Null: mean of other groups | 40 | -0.0 | 0.116 | 0.148 | 0.41 |
| SoyNAM | mlp | Random CV | 40 | 0.253 | 0.262 | 0.327 | 0.517 |
| SoyNAM | mlp | Importance-weighted CV | 40 | 0.237 | 0.249 | 0.33 | 0.352 |
| SoyNAM | mlp | Cluster CV | 40 | -0.016 | 0.136 | 0.167 | 0.665 |
| SoyNAM | mlp | Leave-group-out CV | 40 | -0.06 | 0.132 | 0.166 | 0.682 |
| SoyNAM | mlp | kNNDM-CV (proposed) | 40 | 0.032 | 0.152 | 0.191 | 0.573 |
| SoyNAM | mlp | Null: mean of other groups | 40 | -0.0 | 0.121 | 0.154 | 0.584 |
| SoyNAM | rkhs | Random CV | 40 | 0.335 | 0.335 | 0.397 | -0.064 |
| SoyNAM | rkhs | Importance-weighted CV | 40 | 0.315 | 0.318 | 0.397 | -0.19 |
| SoyNAM | rkhs | Cluster CV | 40 | 0.01 | 0.14 | 0.174 | 0.538 |
| SoyNAM | rkhs | Leave-group-out CV | 40 | 0.02 | 0.13 | 0.172 | 0.595 |
| SoyNAM | rkhs | kNNDM-CV (proposed) | 40 | 0.058 | 0.18 | 0.221 | 0.35 |
| SoyNAM | rkhs | Null: mean of other groups | 40 | -0.0 | 0.144 | 0.171 | 0.325 |
| CIMMYT wheat | lightgbm | Random CV | 12 | 0.144 | 0.183 | 0.221 | 0.14 |
| CIMMYT wheat | lightgbm | Importance-weighted CV | 12 | 0.108 | 0.145 | 0.186 | 0.42 |
| CIMMYT wheat | lightgbm | Cluster CV | 12 | -0.202 | 0.243 | 0.301 | -0.434 |
| CIMMYT wheat | lightgbm | Leave-group-out CV | 12 | -0.046 | 0.167 | 0.203 | 0.147 |
| CIMMYT wheat | lightgbm | kNNDM-CV (proposed) | 12 | 0.02 | 0.139 | 0.175 | 0.385 |
| CIMMYT wheat | lightgbm | Null: mean of other groups | 12 | 0.0 | 0.149 | 0.187 | -0.056 |
| CIMMYT wheat | mlp | Random CV | 12 | 0.046 | 0.132 | 0.17 | 0.594 |
| CIMMYT wheat | mlp | Importance-weighted CV | 12 | 0.013 | 0.133 | 0.168 | 0.566 |
| CIMMYT wheat | mlp | Cluster CV | 12 | -0.25 | 0.279 | 0.315 | 0.462 |
| CIMMYT wheat | mlp | Leave-group-out CV | 12 | -0.135 | 0.187 | 0.22 | 0.462 |
| CIMMYT wheat | mlp | kNNDM-CV (proposed) | 12 | -0.047 | 0.165 | 0.192 | 0.497 |
| CIMMYT wheat | mlp | Null: mean of other groups | 12 | 0.0 | 0.156 | 0.178 | 0.168 |
| CIMMYT wheat | rkhs | Random CV | 12 | 0.206 | 0.242 | 0.28 | 0.622 |
| CIMMYT wheat | rkhs | Importance-weighted CV | 12 | 0.18 | 0.214 | 0.253 | 0.874 |
| CIMMYT wheat | rkhs | Cluster CV | 12 | -0.113 | 0.235 | 0.28 | -0.364 |
| CIMMYT wheat | rkhs | Leave-group-out CV | 12 | -0.035 | 0.173 | 0.205 | 0.462 |
| CIMMYT wheat | rkhs | kNNDM-CV (proposed) | 12 | 0.095 | 0.184 | 0.24 | 0.371 |
| CIMMYT wheat | rkhs | Null: mean of other groups | 12 | -0.0 | 0.159 | 0.187 | 0.301 |
