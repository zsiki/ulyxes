#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
.. module:: getts.py
   :platform: Unix, Windows
   :synopsis: Ulyxes - an open source project to drive total stations and
       publish observation results.  GPL v2.0 license Copyright (C)
       2010- Zoltan Siki <siki.zoltan@epito.bme.hu>.

.. moduleauthor:: Zoltan Siki <siki.zoltan@epito.bme.hu>

"""
import re
from leicatps1200 import LeicaTPS1200
from leicatcra1100 import LeicaTCRA1100
from leicatca1800 import LeicaTCA1800
from axis10 import Axis10
from trimble5500 import Trimble5500

def GetTs(ts_type):
    """ returns a measure unit object
        :param ts_type: type of total station 110x/120x/1800/axis10/550x
    """
    if re.search('120[0-9]$', ts_type):
        return LeicaTPS1200()
    if re.search('110[0-9]$', ts_type):
        return LeicaTCRA1100()
    if re.search('180[0-9]$', ts_type):
        return LeicaTCA1800()
    if ts_type.lower() == "axis10":
        return Axis10()
    if re.search('550[0-9]$', ts_type):
        return Trimble5500()
    return None
