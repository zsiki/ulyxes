#!/usr/bin/env python
"""
.. module:: robotplus.py

.. moduleauthor:: Zoltan Siki

Sample application to node by the totalstation

"""

from sys import argv, path, exit
import logging
import os.path

# check PYTHONPATH
if len([p for p in path if 'pyapi' in p]) == 0:
    if os.path.isdir('../pyapi/'):
        path.append('../pyapi/')
    else:
        print("pyapi not found")
        print("Add pyapi directory to the Python path or start your application from ulyxes/pyapps folder")
        sys.exit(1)

from angle import Angle
from getiface import GetIface
from getts import GetTs
from totalstation import TotalStation

if len(argv) < 3:
    print(f"Usage: {argv[0]} instrument interface 1/0 bluetooth_port")
    print("  Istrument: 1800|1100|1200|axis10|5500")
    print("  interface: /dev/ttyUSBx|XX:XX:XX:XX:XX:XX")
    exit(1)

if len(argv) < 4:
    yes = 1
else:
    yes = int(argv[3])

if yes:
    dhz = Angle(0)
    dv = Angle(30, "DEG")
else:
    dhz = Angle(30, "DEG")
    dv = Angle(0)

kwargs = {}
if len(argv) > 4:
    kwargs={'port': int(argv[4])}

si = GetIface(argv[2], **kwargs)
mu = GetTs(argv[1])
if si.state != si.IF_OK:
    exit(1)

ts = TotalStation("yes/no", mu, si)

logging.getLogger().setLevel(logging.DEBUG)
shz = Angle(0)
sv = Angle(90, "DEG")
n = 3

try:
    ts.SetATR(0)
except:
    pass
ts.Move(shz, sv, 0)

for i in range(n):
    hz1 = shz - dhz
    v1 = sv - dv
    ts.Move(hz1, v1, 0)
    hz2 = shz + dhz
    v2 = sv + dv
    ts.Move(hz2, v2, 0)

ts.Move(shz, sv, 0)
