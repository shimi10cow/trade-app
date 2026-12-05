set -e
for per in p old anc; do
  python run_t.py $per EURUSD GBPUSD AUDUSD EURJPY GBPJPY AUDJPY CADJPY CHFJPY USDCAD USDCHF > rt_$per.txt 2>&1 &
done
wait
for per in p old anc; do
  (python feat_loc2.py t$per EURUSD GBPUSD AUDUSD EURJPY GBPJPY AUDJPY CADJPY CHFJPY USDCAD USDCHF && python exits.py t$per EURUSD GBPUSD AUDUSD EURJPY GBPJPY AUDJPY CADJPY CHFJPY USDCAD USDCHF) > ft_$per.txt 2>&1 &
done
wait
