#!/bin/bash
PY=/home/user/venv/bin/python
run(){ $PY timeline.py cr "$@" 2>&1 | tail -1; }
run "SPR J Big Data" 2196-1115 400
run "SPR Complex Intell Syst" 2198-6053 400
run "SPR Sci Rep" 2045-2322 400
run "SPR BMC Bioinformatics" 1471-2105 400
run "SPR J Cheminformatics" 1758-2946 300
run "SPR BMC Med Inform Decis Mak" 1472-6947 400
run "SPR Biomed Eng Online" 1475-925X 300
run "SPR Health Inf Sci Syst" 2047-2501 200
run "SPR J Transl Med" 1479-5876 400
run "SPR Plant Methods" 1746-4811 300
run "SPR AI Review" 1573-7462 300
run "SPR Applied Intelligence" 1573-7497 400
run "SPR Cognitive Computation" 1866-9964 300
run "SPR IJMLC" 1868-808X 300
run "SPR Machine Learning" 1573-0565 300
run "SPR Neural Comput Appl" 1433-3058 400
run "SPR JKSU-CIS" 2213-1248 300
run "SPR J Cloud Comput" 2192-113X 200
run "NAT npj Digit Med" 2398-6352 300
run "NAT Commun Biol" 2399-3642 400
run "NAT Sci Data" 2052-4463 400
run "NAT Commun Med" 2730-664X 300
run "SPR Genome Biol" 1474-760X 300
run "SPR Microbiome" 2049-2618 300
run "SPR BMC Med Imaging" 1471-2342 300
run "SPR Brain Informatics" 2198-4026 200
run "SPR J Imaging Inform Med" 2948-2933 300
run "SPR Insights Imaging" 1869-4101 300
run "SPR Visual Comput Ind Biomed Art" 2524-4442 200
run "SPR Front Comput Sci" 2095-2236 200
run "SPR BMC Genomics" 1471-2164 300
run "SPR Cancer Imaging" 1470-7330 200
