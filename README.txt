Create a mask for cold head shadow (or whatever else)

This program will ask for two input files and produce one output file,
(1) *.sfrm frame with area to masked and (2) *_am_#_0001.sfrm mask from saint
e.g. mo_data_02_0086.sfrm and mo_data_am_02_0001.sfrm
NOTE: your header information for the new mask file will be pulled from the *_am_#_0001.sfrm file

it will prompt you to select file (1), and then file (2).

Add points with LEFT CLICK (or a key press) to make your new mask, RIGHT CLICK will delete last point(s).
MIDDLE CLICK (or ENTER) to save points.
Note that the points you add must be put in continuous path to make your abitrary polygon 
i.e. it will connect the succesive mouse clicks

LEFT CLICK again will show you the mask you made, and then show you the new mask file.
LEFT CLICK to exist.

you will get a file called NEW_*_am_#_0001.sfrm  - paste this over your old mask file in the WORK directory
you can use EXISTING mask files in the command line version of SAINT.

if you have a \work directory it will go into that folder, otherwise it will go into the directory of the image frame