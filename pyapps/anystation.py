#!/usr/bin/env python
"""
.. module:: blindorientation.py

.. moduleauthor:: Zoltan Siki

Get coordinates of station using known prisms nearby

    argv[1]: input coordinate file
    argv[2]: instrument height, default 0.00

    OBSERVATIONS MADE IN FACE LEFT ONLY
"""

from math import pi, sin, cos, hypot
import numpy as np
from angle import Angle
from freestation import Freestation

class AnyStation():
    """ calculate station coordinates having no information about 
        station coorcinates and target ids

        :param ts: total station object
        :param gama: path to gama-local
        :param coords: target coordinates
        :param ts: total station instant
        :param ih: instrument height, default 0.00
    """

    def __init__(self, coords, ts, gama, ih=0.00, dist_tol=0.05,
                 max_prism=12):
        """ initialize
        """
        self.coords = coords
        self.ts = ts
        self.gama = gama
        self.ih = ih
        self.dist_tol = dist_tol
        self.max_prism = max_prism

    def get_obs(self):
        """ search prism and collect observations
            :param max_prism: limit for maximum number of prizm

            :returns: observations to found prisms
        """
        obs = []
        act_angle = Angle(0.0)
        ans = self.ts.Move(act_angle, Angle(pi/2))
        last_angle = 0.0
        act = 0
        self.ts.SetEDMMode('STANDARD')
        while act < self.max_prism:
            ans = self.ts.PowerSearch(1)
            if not 'errorCode' in ans:
                self.ts.Measure()
                o = self.ts.GetMeasure()
                if 'errorCode' in o:
                    o = self.ts.GetAngles()
                    act_angle = o['hz']
                elif 'hz' in o:
                    act_angle = o['hz']
                    if act_angle.GetAngle() < last_angle:
                        break
                    obs.append(o)
                self.ts.Move(act_angle+Angle(3, 'DEG'), Angle(pi/2))  # move forward for next
            act += 1
        return obs

    def get_coords(self, obs):
        """ calculate relative coordinates from station at the origin

            :param obs: observations to points
        """
        rel_coords = []
        for o in obs:
            if 'distance' in o:
                coo = {}
                coo['east'] = o['distance'] * sin(o['v'].GetAngle()) * sin(o['hz'].GetAngle())
                coo['north'] = o['distance'] * sin(o['v'].GetAngle()) * cos(o['hz'].GetAngle())
                coo['elev'] = o['distance'] * cos(o['v'].GetAngle()) + self.ih
                rel_coords.append(coo)
        return rel_coords

    def dist_matrix(self, coords):
        """ calculate distances among points in all combination

            :param coords: input coordinates
            :returns: numpy array with distances
        """
        n = len(coords)
        dm = np.zeros((n, n))
        for i, i_item in enumerate(coords):
            for j, j_item in enumerate(coords):
                if i < j:
                    dm[i, j] = hypot(hypot(i_item['east'] - j_item['east'],
                                           i_item['north'] - j_item['north']),
                                     i_item['elev'] - j_item['elev'])
                else:
                    dm[i, j] = dm[j, i]
        return dm

    def find_dist(self, d, d_mat):
        """ find distances in matrix close to a given

            :param d: given distance
            :param d_mat: distance matrix
            :returns: indices of close distances
        """
        n, m = d_mat.shape
        res = []
        for i in range(n):
            for j in range(i+1, m):
                if abs(d_mat[i, j] - d) <= self.dist_tol:
                    res.append((i,j))
        return res

    def highest_freq(self, lst):
        """ find highest frequency item in list

            :param lst: list to find higest frequency item
            :returns: tuple higest frequency item and number occurency
        """
        if len(lst) == 0:
            return None, 0
        freq = {}
        for item in lst:
            freq[item] = freq.get(item, 0) + 1
        w = sorted(zip(freq.keys(), freq.values()), reverse=True,
                   key=lambda x: x[1])
        # if more then one item have the same highest frequency
        # return false value
        if len(w) > 1 and w[0][1] == w[1][1]:
            return None, 0
        return w[0]

    def run(self, obs=None):
        """ power search for prism clockwise and calculate
            station coordinates from observations
        """
        if not 'POWERSEARCH' in self.ts.measureUnit.GetCapabilities():
            return None
        if obs is None:
            obs = self.get_obs()    # measure to prisms
        rel_coords = self.get_coords(obs)   # calculate relative coordinates to station
        d_abs = self.dist_matrix(self.coords)
        d_rel = self.dist_matrix(rel_coords)
        # compare distances to find point ids to observations
        n, m = d_rel.shape
        ids = [[] for i in range(n)]    # empty lists to posible point ids
        for i in range(n):              # for all found prism
            for j in range(i+1, m):
                dist = d_rel[i, j]      # distance to look for
                # collect similiar distances from the calculated distances
                indices = self.find_dist(dist, d_abs)
                # add both ends to the list as posible point id
                for ind in indices:
                    ids[i].append(self.coords[ind[0]]['id'])
                    ids[i].append(self.coords[ind[1]]['id'])
                    ids[j].append(self.coords[ind[0]]['id'])
                    ids[j].append(self.coords[ind[1]]['id'])
        # get point id by highest frequency in ids lists
        target_ids = []
        for i in ids:
            fr_id, fr_num = self.highest_freq(i)
            if fr_num > 1:
                target_ids.append(fr_id)
            else:
                target_ids.append(None)
        for i, o in enumerate(obs):
            if target_ids is not None:
                o['id'] = target_ids[i]
        obs = [o for o in obs if 'id' in o]
        # add station to obs
        obs = [{'station': 'STATION', 'ih': self.ih}] + obs
        # add station to coords
        coords = [{'id': 'STATION'}] + self.coords
        fs = Freestation(obs, coords, self.gama, 3)
        return fs.Adjustment()

if __name__ == "__main__":
    from sys import argv
    from getreader import GetCooReader
    #from georeader import GeoReader
    from serialiface import SerialIface
    from leicatps1200 import LeicaTPS1200
    from totalstation import TotalStation
    from filegen import ObsGen

    st_id = None
    gen_obs = False
    if len(argv) < 2:
        print(f"usage: {argv[0]} coordinate_file [station_id]")
        print("  if second parameter given no search for prisms,")
        print("  but the station coordinates have to be in coordinate file")
        exit()
    if len(argv) > 2:
        gen_obs = True
        st_id = argv[2]
    g = GetCooReader(argv[1])
    coo = g.Load()
    mu = LeicaTPS1200()
    iface = SerialIface('/dev/ttyUSB0')
    ts = TotalStation('1200', mu, iface)
    a_s = AnyStation(coo, ts, 'gama-local', 0.366, 0.05)
    if gen_obs:
        # test without instrument
        og = ObsGen(coo, st_id)
        observations = og.run()[1:]     # station info removed!
        w = a_s.run(observations)
    else:
        w = a_s.run()
    print(w)
