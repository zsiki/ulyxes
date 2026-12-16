#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
.. module:: measurematrix.py

.. moduleauthor:: Jozsef Attila Janko, Bence Takacs, Zoltan Siki (code optimalization)

Sample application of Ulyxes PyAPI to measure within a rectangular area
   :param argv[1] (int): number of horizontal intervals (between measurements), default 1 (perimeter only)
   :param argv[2] (int): number of vertical intervals(between measurements), default 1 (perimeter only)
   :param argv[3] (sensor): 1100/1800/1200/5500/axis10, default 1100
   :param argv[4] (port): serial port, default /dev/ttyUSB0
   :param argv[5]: output file, default stdout

usage: python measurematrix.py 9 3 1100 COM5
"""
import sys
import os.path

# check PYTHONPATH
if len([p for p in sys.path if 'pyapi' in p]) == 0:
    if os.path.isdir('../pyapi/'):
        sys.path.append('../pyapi/')
    else:
        print("pyapi not found")
        print("Add pyapi directory to the Python path or start your application from ulyxes/pyapps folder")
        sys.exit(1)

from angle import Angle
from getiface import GetIface
from totalstation import TotalStation
from getwriter import GetWriter
from getts import GetTs
from trimble5500 import Trimble5500

if __name__ == "__main__":
    if sys.version_info[0] > 2:  # Python 3 compatibility
        raw_input = input

    if len(sys.argv) == 1:
        print(f"Usage: {sys.argv[0]} [horizontal_steps [vertical_steps [instrument [dev [output_file [port]]]]]]")
        sys.exit(1)
    # set horizontal stepping interval dh_nr
    dh_nr = 1
    if len(sys.argv) > 1:
        try:
            dh_nr = int(sys.argv[1])
        except ValueError:
            print("invalid numeric value " + sys.argv[1])
            sys.exit(1)
    # set vertical stepping interval dv_nr
    dv_nr = 1
    if len(sys.argv) > 2:
        try:
            dv_nr = int(sys.argv[2])
        except ValueError:
            print("invalid numeric value " + sys.argv[2])
            #sys.exit(1)
    # set instrument
    stationtype = '1200'
    if len(sys.argv) > 3:
        stationtype = sys.argv[3]
    mu = GetTs(stationtype)
    if mu is None:
        print("unsupported instrument type")
        sys.exit(1)
    # set port
    dev = '/dev/ttyUSB0'    # default
    if len(sys.argv) > 4:
        dev = sys.argv[4]
    fn = "stdout"
    if len(sys.argv) > 5:
        fn = sys.argv[5]
    port = 1                # default
    if len(sys.argv) > 6:
        port = int(sys.argv[6])
    iface = GetIface(dev, port=port)
    if iface.state != iface.IF_OK:
        print("serial/bluetooth interface error")
        sys.exit(1)
    # set output file name

    fn = sys.argv[5] if len(sys.argv) > 5 else None
    wrt = GetWriter(fn, angle='DEG', dist='.3f')
    if wrt.GetState() != wrt.WR_OK:
        sys.exit(-1)    # open error
    ts = TotalStation(stationtype, mu, iface, wrt)
    if isinstance(mu, Trimble5500):
        print("Please change to reflectorless EDM mode (MNU 722 from keyboard)")
        print("and turn on red laser (MNU 741 from keyboard) and press enter!")
        raw_input()
    else:
        ts.SetATR(0) # turn ATR off
        ts.SetEDMMode('RLSTANDARD') # reflectorless distance measurement
        ts.SetRedLaser(1) # turn red laser on

    w = raw_input("Target on lower left corner and press Enter")
    w1 = ts.GetAngles()
    w = raw_input("Target on upper right corner and press Enter")
    w2 = ts.GetAngles()

    dh = (w2['hz'].GetAngle() - w1['hz'].GetAngle()) / dh_nr
    dv = (w2['v'].GetAngle() - w1['v'].GetAngle()) / dv_nr
    # measurement loops
    for i in range(dh_nr+1): # horizontal loop
        measdir = i % 2 # check modulo
        hz = Angle(w1['hz'].GetAngle() + i * dh, 'RAD')
        for j in range(dv_nr+1): # vertical loop
            if measdir == 0:
                # move downward at odd steps to right
                ts.Move(hz, Angle(w1['v'].GetAngle() + j * dv, 'RAD'))
            else:
                # move upward at event steps to right
                ts.Move(hz, Angle(w2['v'].GetAngle() - j * dv, 'RAD'))
            ts.Measure()

            meas = ts.GetMeasure()
            if ts.measureIface.state != ts.measureIface.IF_OK or 'errorCode' in meas:
                print('FATAL Cannot measure point')
