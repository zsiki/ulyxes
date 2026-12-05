#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
.. module:: getwriter.py
   :platform: Unix, Windows
   :synopsis: Ulyxes - an open source project to drive total stations and
       publish observation results.  GPL v2.0 license Copyright (C)
       2010- Zoltan Siki <siki.zoltan@epito.bme.hu>.

.. moduleauthor:: Zoltan Siki <siki.zoltan@epito.bme.hu>

"""
import re
from csvwriter import CsvWriter
from geowriter import GeoWriter
from dbwriter import DbWriter
from httpwriter import HttpWriter
from echowriter import EchoWriter

CSV_OPS = ['name', 'angle', 'dist', 'dt', 'filt', 'mode', 'sep', 'header', 'pid']
HTTP_OPS = ['name', 'angle', 'dist', 'dt', 'filt', 'mode']
GEO_OPS = ['name', 'angle', 'dist', 'dt', 'filt', 'mode']
DB_OPS = ['table', 'name', 'angle', 'dist', 'dt', 'filt']
ECH_OPS = ['name', 'angle', 'dist', 'dt', 'filt']

def GetWriter(path, **kwargs):
    """ return a writer object
        :param path: path to the target of the writer
        :returns: a writer object
    """
    writer = None
    if re.search('^http[s]?://', path):
        kwa = { key: value for (key, value) in kwargs.items() if key in HTTP_OPS}
        writer = HttpWriter(url=path, **kwa)
    elif re.search(r'\.sqlite$', path) or re.search(r'\.db$', path) or \
         re.search(r'^postgres:', path):
        kwa = { key: value for (key, value) in kwargs.items() if key in DB_OPS}
        writer = DbWriter(path, **kwa)
    elif re.search(r'\.txt$', path) or re.search(r'\.csv$', path):
        kwa = { key: value for (key, value) in kwargs.items() if key in CSV_OPS}
        writer = CsvWriter(fname=path, **kwa)
    elif re.search(r'\.coo$', path) or re.search(r'\.geo$', path):
        kwa = { key: value for (key, value) in kwargs.items() if key in GEO_OPS}
        writer = GeoWriter(fname=path, **kwa)
    else:
        kwa = { key: value for (key, value) in kwargs.items() if key in ECH_OPS}
        writer = EchoWriter(name, **kwa)
    return writer
