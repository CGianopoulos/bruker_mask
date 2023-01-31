import io
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import time
from matplotlib.path import Path
from tkinter import Tk
from tkinter.filedialog import askopenfilename, askdirectory, asksaveasfilename
from tkinter import *
import tkinter as tk


# Function
def ReadBruker(FrameIn):
    # read first 240 bytes and store the Bruker Format, Frame Version and HdrBlks as INT values for later
    # We know the contents and locations of things in the first 240 bytes but need some of it to decide when the header ends
    # alternatively I suppose we could look for the bytes '\x1a\x04' to find the end of the header ?
    HdrData = (FrameIn.read(240))
    BFormat = int(HdrData[8:80])
    # turn byte object to int - each header line is 80 bytes with first 8 being the label
    #print('BFormat= ', BFormat)
    BVersion = int(HdrData[88:160])
    #print('BVersion= ', BVersion)
    HdrBlks = int(HdrData[168:240])
    #print('HdrBlks= ', HdrBlks)

    HdrBlksize = (512 * HdrBlks)  # size in bytes
    FrameIn.seek(0)  # go back to first byte and to read full header
    FullHdr = FrameIn.read(HdrBlksize)
    #   save the header block just to have it - remove later
    #   with open('header.txt','wb') as f:
    #       f.write(FullHdr)

    # Start picking out the bytes to store values to figure out how the pixels come in the rest of the file
    NPixBHexArr = bytearray(FullHdr[FullHdr.find(
        b'NPIXELB:')+8:FullHdr.find(b'NPIXELB:')+80]).strip().split()
    NPixB = int(NPixBHexArr[0])  # this is the bytes per pixel of image block
    NPixB2 = int(NPixBHexArr[1])  # bytes per pixel of underflow table block

    NRowsArr = bytearray(FullHdr[FullHdr.find(
        b'NROWS  :')+8:FullHdr.find(b'NROWS  :')+80]).strip().split()
    NColsArr = bytearray(FullHdr[FullHdr.find(
        b'NCOLS  :')+8:FullHdr.find(b'NCOLS  :')+80]).strip().split()
    NRows = int(NRowsArr[0])
    NCols = int(NColsArr[0])

    TotSize = NPixB * NRows * NCols
    ImgBlk = FrameIn.read(TotSize)
    #    print('NPixB, rows, cols',NPixB, NRows, NCols)
    #    with open('imgblk.txt','wb') as f:
    #        f.write(ImgBlk)
    if BFormat == 100:
        # set up and read UnderFlow/OverFlow Table - not using it for this program but its here for future if needed
        #NUnder = int(FullHdr[FullHdr.find(b'NOVERFL:')+8:FullHdr.find(b'NOVERFL:')+20])
        NOverArr = bytearray(FullHdr[FullHdr.find(
            b'NOVERFL:')+8:FullHdr.find(b'NOVERFL:')+80]).strip().split()

        NUnder = int(NOverArr[0])
        NPixU = NPixB2
        # NUnder is number of underflows - the under flow table size is NPixB * Nunder padded to multiple of 16
        if NUnder % 16 > 0:
            NUnder = 16 - ((NUnder * NPixU) % 16) + (NUnder*NPixU)
#        FrameIn.seek(HdrBlksize+TotSize) - don't need to jump around like this unless find() moves around the position ?
        UnderTable = FrameIn.read(NUnder)

        # set up and read 2-byte OverFlow Table
        NOver2 = int(NOverArr[1])
        if NOver2 % 16 > 0:
            NOver2 = 16 - ((NOver2 * 2) % 16) + (NOver2*2)
#        FrameIn.seek(HdrBlksize+NUnder+TotSize) - don't need to jump around like this unless find() moves around the position ?
        Over2Table = FrameIn.read(NOver2)

        # set up and read 4-byte OverFlow Table
        NOver4 = int(NOverArr[2])
        if NOver4 % 16 > 0:
            NOver4 = 16 - ((NOver4 * 4) % 16) + (NOver4 * 4)
#        FrameIn.seek(HdrBlksize+NUnder+NOver2) - don't need to jump around like this unless find() moves around the position ?
        Over4Table = FrameIn.read(NOver4)
    elif BFormat == 86:
        # do this later
        print('Not done with Bruker Format 86 yet')

    hexarr = bytearray(ImgBlk)
    ImgArray = np.frombuffer(hexarr, dtype=np.int8)
    return ImgArray, FullHdr, NRows, NCols
############################################################################################


# Everything is working so much as I can read in the old mask frame, add new mask area
# and use original mask header file to print into output new mask file
# Now we just need to add the tk file opening, and then add the data frame to see the shade for plotting
Tk().withdraw()
FrameFile = tk.filedialog.askopenfilename(title="Select an image File", filetypes=[
                                          ("sfrm file", "*.sfrm")], initialdir='..')
OldMaskFile = tk.filedialog.askopenfilename(title="Select your bad mask File", filetypes=[
                                            ("sfrm file", "*.sfrm")], initialdir=os.path.dirname(FrameFile)+'/work')

# read / Process the frame file
with open(FrameFile, 'rb') as FrameIn:
    array1, FullHdrFrame, NRows, NCols = ReadBruker(FrameIn)

# read / process the mask file
with open(OldMaskFile, 'rb') as FrameIn:
    array_M, FullHdrMask, NRows, NCols = ReadBruker(FrameIn)


# This part replaces overflows to remove negative values but not 'correctly'
# in the future might want to make it properly read the over and underflows tables
# but for now who cares...also not needed for the Old Mask just Image
if min(array1) < -1:
    array1 = np.where(array1 < 0, array1 + 255, array1)
    array1 += 64

#    put them into the right pixel order again
BFrame = array1.reshape((NRows, NCols))
emptymask = array_M.reshape((NRows, NCols))

#    start to plot
plt.ion()
fig = plt.imshow(BFrame, vmin=60, vmax=150, cmap='gray')
plt.title('Left Click (or other keys) - Set points\n Right Click (or Del / Bkspc) - Delete points\n Middle Click (or Enter) - Save points\nClick plot when finished', fontsize=10)
plt.waitforbuttonpress()

# button click stuff:
pts = np.asarray(plt.ginput(-1, timeout=-1))  # set the polygon vertices

plt.fill(pts[:, 0], pts[:, 1], 'r')
# fill polygon
x, y = np.meshgrid(np.arange(NCols), np.arange(NRows)
                   )  # make a canvas with coordinates
x, y = x.flatten(), y.flatten()
points = np.vstack((x, y)).T

p = Path(pts)                       # connect the vertices
grid = p.contains_points(points)    # fill
mask = grid.reshape(NRows, NCols)       # fix image size

plt.waitforbuttonpress()
# now we just need to modify values - noting that 0 is masked and 127 is unmasked
# also, that the array called mask has 0 set to NO MASK and 1 set to MASKED
mask = np.where(mask == 0, 127, 0)
# Convert mask arrray so that 0 is masked and 127 is unmasked

# sum elements from emptymask and the edited one
NewMask = np.add(emptymask, mask)
# Now we have three values in mask file
# UN Masked in BOTH = 127*2
# Masked in BOTH files = 0
# Masked in only ONE file = 127
# We want pixels masked in EITHER files to be 0 values and UN masked to be 127
NewMask = np.where(NewMask > 0, NewMask-127, NewMask)
plt.close()
plt.imshow(NewMask, vmin=60, vmax=150, cmap='gray')
plt.title('Click on plot to close', fontsize=12)
plt.waitforbuttonpress()
# Now we convert the np array back into the hex byte stream and write mask file out

# doesnt look like it needs reshape-1 but it for sure needs astype set back to int8
NewMask = NewMask.astype(dtype='int8')

NewMaskBytes = NewMask.tobytes()


MaskOut = 'NEW_' + os.path.basename(OldMaskFile)
OutFile = os.path.join(os.path.dirname(OldMaskFile), MaskOut)
with open(OutFile, 'wb') as f:
    f.write(FullHdrMask)
    f.write(NewMaskBytes)
