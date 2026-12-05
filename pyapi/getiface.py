#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
.. module:: webiface.py
   :platform: Unix, Windows
   :synopsis: Ulyxes - an open source project to drive total stations and
       publish observation results.  GPL v2.0 license Copyright (C)
       2010- Zoltan Siki <siki.zoltan@epito.bme.hu>.

.. moduleauthor:: Zoltan Siki <siki.zoltan@epito.bme.hu>

"""
import re
from pathlib import Path
from serialiface import SerialIface
from bluetoothiface import BluetoothIface
from localiface import LocalIface

SER_OPS = ["name", "baud", "byteSize", "parity", "stop", "timeout", 
           "eomREAD", "eomWrite"]
BLU_OPS = ["name", "port", "timeout", "eomREAD", "eomWrite"]

def GetIface(dev, **kwargs):
    """ get interface object

        :param dev: serial port name of bluetooth mac
        :param port: bluetooth port
        :returns: iface object
    """
    iface = None
    if re.search(r'^/dev/tty', dev) or re.search(r'^COM[0-9]+', dev):
        kwa = { key: value for (key, value) in kwargs.items() if key in SER_OPS}
        iface = SerialIface(dev, **kwa)
    elif re.search(r'^([0-9a-fA-F]{2}:){5}[0-9a-zA-Z]{2}$', dev):
        kwa = { key: value for (key, value) in kwargs.items() if key in BLU_OPS}
        iface = BluetoothIface(dev, **kwa)
    else:
        file = Path(dev)
        if file.is_file():
            iface = LocalIface(fname=dev, **kwargs)
    return iface
