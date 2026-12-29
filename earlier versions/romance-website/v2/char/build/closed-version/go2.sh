cd /tmp/c;(python3 pair.py 13 >p.log 2>&1 & python3 pair.py 24 >p2.log 2>&1;wait);grep -h Error p.log p2.log; python3 mont.py m.jpg 2 p1.png p2.png p3.png p4.png
