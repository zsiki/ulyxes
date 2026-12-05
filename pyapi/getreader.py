#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
.. module:: getreader.py
   :platform: Unix, Windows
   :synopsis: Ulyxes - an open source project to drive total stations and
       publish observation results.  GPL v2.0 license Copyright (C)
       2010- Zoltan Siki <siki.zoltan@epito.bme.hu>.

.. moduleauthor:: Zoltan Siki <siki.zoltan@epito.bme.hu>

"""
import re
from httpreader import HttpReader
from georeader import GeoReader
from csvreader import CsvReader
from dbreader import DbReader

HTTP_OPS = ["name", "pids", "ptys"]
CSV_OPS = ["name", "separator", "filt", "fields", "numeric"]
COO_OPS = ["name", "filt"]
DB_OPS = ["name", "filt"]

def GetCooReader(path, **kwargs):
    """ Create a coordinate reader 

        :param path: path/url to file/service
        :returns: reader object
    """
    if re.search('^http[s]?://', path):
        kwa = { key: value for (key, value) in kwargs.items() if key in HTTP_OPS}
        reader = HttpReader(url=path, **kwa)
    elif re.search(r'\.txt$', path) or re.search(r'\.csv$', path):
        kwa = { key: value for (key, value) in kwargs.items() if key in CSV_OPS}
        reader = CsvReader(fname=path, **kwa)
    elif re.search(r'\.coo$', path):
        kwa = { key: value for (key, value) in kwargs.items() if key in COO_OPS}
        reader = GeoReader(fname=path, **kwa)
    elif re.search(r'\.sqlite$', path) or re.search(r'\.db$', path) or \
         re.search(r'^postgres:', path):
        kwa = { key: value for (key, value) in kwargs.items() if key in DB_OPS}
        sql = f'SELECT {",".join(kwargs['filt'])} FROM {kwargs['table']}'
        reader = DbReader(path, sql, **kwa)
    else:
        reader = None
    return reader

if __name__ == "__main__":
    from sys import argv
    rd = GetCooReader(argv[1], name="demo")
    print(rd.GetName())
    print(rd.Load())
