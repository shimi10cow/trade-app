V=C,C_str,C_L14,C_L14_str,C_caex,CA,C_nodev,C_dside
P="CHFJPY EURJPY AUDJPY CADJPY GBPJPY"
for per in p old anc; do
  python gen2.py $per $V $P > c_$per.txt 2>&1 &
done
python gen2.py p DL,DL_z1 USDCHF > dl_p.txt 2>&1 &
wait
python gen2.py old DL,DL_z1 USDCHF > dl_old.txt 2>&1 &
python gen2.py anc DL,DL_z1 USDCHF > dl_anc.txt 2>&1 &
wait
