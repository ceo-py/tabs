"""b29c_measure.py - measure the TAB band geometry of one video frame.

The Nikola Gugoski videos put the notation on a black band at the bottom of the
frame.  Per column this helper finds the topmost black pixel (the picture above
the band is bright), and the median over all columns is the band edge.

    py -3.14 b29c_measure.py <frame.png>
"""
import sys

from PIL import Image
import numpy as np


def main():
    a = np.asarray(Image.open(sys.argv[1]).convert('L'))
    h, w = a.shape
    dark = a < 24
    # per column: first black row from the bottom
    tops = []
    for x in range(w):
        col = np.nonzero(dark[:, x])[0]
        tops.append(col.min() if len(col) else h)
    tops = np.array(tops)
    edge = int(np.median(tops))
    # the band may be covered by the tab text in some columns - take the
    # most common value instead of the median when they disagree
    vals, counts = np.unique(tops, return_counts=True)
    common = int(vals[counts.argmax()])
    if abs(common - edge) <= 6:
        edge = common
    print('%dx%d  band edge row=%d  -> bbox [0, %d, %d, %d]'
          % (w, h, edge, edge - edge % 2, w, h - edge - (h - edge) % 2))


if __name__ == '__main__':
    main()
