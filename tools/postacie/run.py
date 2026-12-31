import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import importlib; k=sys.argv[sys.argv.index('--')+1]; from lib import *
B,C=getattr(importlib.import_module(k),k)(); size=int(sys.argv[sys.argv.index('--')+2]); os.makedirs(HERE+'out',exist_ok=True); build(k,B,C,size=size,out=HERE+'out')
