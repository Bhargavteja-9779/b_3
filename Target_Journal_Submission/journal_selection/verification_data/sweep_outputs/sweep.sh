#!/bin/bash
PY=/home/user/venv/bin/python
run(){ $PY timeline.py "$@" 2>&1 | tail -1; }
# OUP
run pm "OUP Bioinformatics" "Bioinformatics" 200
run pm "OUP GigaScience" "Gigascience" 200
run pm "OUP JAMIA" "J Am Med Inform Assoc" 200
run pm "OUP Database" "Database (Oxford)" 200
run pm "OUP Bioinform Adv" "Bioinform Adv" 200
run pm "OUP Eur Heart J Digit Health" "Eur Heart J Digit Health" 200
run pm "OUP Cereb Cortex" "Cereb Cortex" 200
run pm "OUP Brain Commun" "Brain Commun" 200
run pm "OUP Sleep" "Sleep" 200
run pm "OUP Nucleic Acids Res" "Nucleic Acids Res" 200
run pm "OUP Mol Biol Evol" "Mol Biol Evol" 150
# Frontiers
run pm "Frontiers Plant Sci" "Front Plant Sci" 250
run pm "Frontiers Public Health" "Front Public Health" 250
run pm "Frontiers Bioeng Biotechnol" "Front Bioeng Biotechnol" 250
run pm "Frontiers Med" "Front Med (Lausanne)" 250
run pm "Frontiers Immunol" "Front Immunol" 250
run pm "Frontiers Genet" "Front Genet" 250
run pm "Frontiers Artif Intell" "Front Artif Intell" 250
run pm "Frontiers Neurosci" "Front Neurosci" 250
run pm "Frontiers Oncol" "Front Oncol" 250
run pm "Frontiers Cell Dev Biol" "Front Cell Dev Biol" 250
run pm "Frontiers Pharmacol" "Front Pharmacol" 250
run pm "Frontiers Physiol" "Front Physiol" 250
run pm "Frontiers Digit Health" "Front Digit Health" 250
run pm "Frontiers Microbiol" "Front Microbiol" 250
run pm "Frontiers Cardiovasc Med" "Front Cardiovasc Med" 250
run pm "Frontiers Neurol" "Front Neurol" 250
run pm "Frontiers Aging Neurosci" "Front Aging Neurosci" 250
run pm "Frontiers Endocrinol" "Front Endocrinol (Lausanne)" 250
run pm "Frontiers Nutr" "Front Nutr" 250
run pm "Frontiers Psychiatry" "Front Psychiatry" 250
run pm "Frontiers Neuroinform" "Front Neuroinform" 200
run pm "Frontiers Hum Neurosci" "Front Hum Neurosci" 250
run pm "Frontiers Mol Biosci" "Front Mol Biosci" 250
