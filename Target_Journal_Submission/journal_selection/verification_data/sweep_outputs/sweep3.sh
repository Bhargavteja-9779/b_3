#!/bin/bash
PY=/home/user/venv/bin/python
run(){ $PY timeline.py "$@" 2>&1 | tail -1; }
while pgrep -f sweep.sh >/dev/null; do sleep 5; done
# Frontiers extras
run pm "Frontiers Bioinform" "Front Bioinform" 200
run pm "Frontiers Radiol" "Front Radiol" 200
run pm "Frontiers Mar Sci" "Front Mar Sci" 100
run pm "Frontiers Vet Sci" "Front Vet Sci" 250
run pm "Frontiers Comput Neurosci" "Front Comput Neurosci" 150
# Elsevier / Cell Press
run pm "ELS Comput Biol Med" "Comput Biol Med" 250
run pm "ELS Artif Intell Med" "Artif Intell Med" 250
run pm "ELS Comput Methods Programs Biomed" "Comput Methods Programs Biomed" 250
run pm "ELS J Biomed Inform" "J Biomed Inform" 250
run pm "ELS Int J Med Inform" "Int J Med Inform" 250
run pm "ELS Comput Struct Biotechnol J" "Comput Struct Biotechnol J" 250
run pm "ELS Neural Netw" "Neural Netw" 250
run pm "ELS Med Image Anal" "Med Image Anal" 250
run pm "ELS Heliyon" "Heliyon" 250
run pm "CELL Patterns" "Patterns (N Y)" 200
run pm "CELL iScience" "iScience" 250
# JMIR / PLOS / Wiley / others
run pm "JMIR J Med Internet Res" "J Med Internet Res" 250
run pm "JMIR Med Inform" "JMIR Med Inform" 250
run pm "JMIR Public Health Surveill" "JMIR Public Health Surveill" 250
run pm "PLOS Comput Biol" "PLoS Comput Biol" 250
run pm "PLOS One" "PLoS One" 250
run pm "WIL Hum Brain Mapp" "Hum Brain Mapp" 200
run pm "WIL Adv Sci" "Adv Sci (Weinh)" 250
run pm "WIL Plant Biotechnol J" "Plant Biotechnol J" 250
run pm "WIL Plant Cell Environ" "Plant Cell Environ" 250
run pm "WIL Plant J" "Plant J" 250
run pm "WIL New Phytol" "New Phytol" 250
# plant / OUP plant journals
run pm "OUP Hortic Res" "Hortic Res" 250
run pm "OUP Plant Physiol" "Plant Physiol" 250
run pm "OUP J Exp Bot" "J Exp Bot" 250
run pm "OUP Plant Cell Physiol" "Plant Cell Physiol" 200
run pm "OUP G3" "G3 (Bethesda)" 250
run pm "OUP Genetics" "Genetics" 250
run pm "AAAS Plant Phenomics" "Plant Phenomics" 250
run pm "BMC BMC Plant Biol" "BMC Plant Biol" 250
run pm "ELS Plant Commun" "Plant Commun" 250
run pm "Springer Theor Appl Genet" "Theor Appl Genet" 250
run pm "Springer Sci Rep PM" "Sci Rep" 250
run pm "Nature Commun PM" "Nat Commun" 250
run pm "ELS Crop J (no PM)" "Crop J" 100
