import sys;sys.path.insert(0,'/tmp/c')
from pair import *
A=sys.argv[1];J={'a':('/tmp/c/q1.png','sit_steps',30,-.21,.23,0,(0,-2.6,1.02),(0,0,.99),80,False),'b':('/tmp/c/q2.png','sit_steps',30,-.21,.23,0,(1.3,-2.2,1.12),(0,0,.99),80,False),'c':('/tmp/c/q3.png','sit_steps',68,-.21,.23,0,(0,-2.6,1.02),(0,0,.99),80,False)}
go([J[A]],(1100,760),24)
