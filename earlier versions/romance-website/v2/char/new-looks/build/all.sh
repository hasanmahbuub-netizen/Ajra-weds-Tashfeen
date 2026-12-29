cd /tmp/d
WIDE=1.4 python3 look2.py 1500 1000 28 out/look2.png > l2.log 2>&1
python3 look1.py 1500 1000 36 out/look1.png > l1.log 2>&1
MOOD=DUSK WIDE=1.75 KEY=11 RIM=20 CX=-1.0 python3 look1.py 1500 1000 28 out/look3src.png > l3.log 2>&1
