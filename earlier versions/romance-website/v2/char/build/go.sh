cd /tmp/c
(python3 t1.py A "${1:-{\}}" >A.log 2>&1 & python3 t1.py T "${2:-{\}}" >T.log 2>&1; wait); grep -hE 'Error|line ' A.log T.log; python3 mont.py m.jpg 2 A1.png A2.png T1.png T2.png
