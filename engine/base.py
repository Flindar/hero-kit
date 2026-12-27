"""Everything a hero file needs: from base import *

  Body, Head                 parents for the parts; Head sits at 1.72 m
  common()                   leather, wood, iron, brass, dark
  boots(), arm(Swing, -1)    legs and arms; arm() returns the grip, build the weapon on it along local z
  Swing, Off                 shoulder of the weapon arm (viewer's left) and of the other arm
Shapes (lathe, tube, ball, ring, slab, strip, folds, Bag) are described in shapes.py.
"""
import sys, os, math
import bpy
from mathutils import Vector
import shapes as S, hand as H, fx as X
from shapes import mat, lathe, tube, ball, ring, slab, strip, folds, curve, empty, rnd, Bag, M
R = math.radians
sc = S.start(); H.sc = sc
Body = empty('Hero'); Head = empty('Head', (0, -.02, 1.72), Body); Swing = empty('Swing', (-.36, .02, 1.36), Body); Off = empty('Off', (.36, .02, 1.36), Body)

def common():
    mat('leather', (.16, .065, .028), .55, grain='leather', bump=.3); mat('wood', (.17, .080, .036), .62, grain='wood', bump=.4); mat('iron', (.30, .31, .34), .35, metal=1, grain='metal', bump=.2)
    mat('brass', (.42, .24, .07), .34, metal=1, grain='metal', bump=.2); mat('dark', (.012, .012, .015), .6)

def boots():
    for s in (-1, 1):
        tube('Leg', 'dark', Body, [(s * .17, .02, .75), (s * .18, .01, .42), (s * .18, .03, .12)], (.15, .125, .10), 20)
        tube('Boot', 'leather', Body, [(s * .18, .05, .30), (s * .18, .04, .12), (s * .185, -.05, .075), (s * .195, -.17, .066)], (.125, .115, .105, .078), 20); ball('Boot', 'leather', Body, (s * .195, -.17, .066), .079, (1, 1.15, .84))

def arm(p, s, sleeve):                             # bent arm with a closed hand; s = -1 weapon side, 1 other side
    tube('Arm', sleeve, p, [(0, 0, .02), (s * .10, .06, -.16), (s * .13, .02, -.32), (s * .13, -.12, -.335)], (.145, .125, .108, .095), 22, 6, .04); ball('Arm', sleeve, p, (0, 0, .02), .147)
    e = empty('Grip', (s * .12, -.30, -.32), p); H.hand(e, side=s, size=(1.15, 1.1, 1.15)); return e
