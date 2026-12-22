#!/bin/bash
set -eu
cd "$(dirname "$0")"
echo 'Gradium Phonon 40M FR · 从 Downloads 校验并复制模型，离线生成第一课。'
.phonon/bin/python phonon_fr.py --install 001
