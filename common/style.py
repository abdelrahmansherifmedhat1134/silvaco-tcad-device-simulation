"""One plot style for the whole repository."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
BLUE, RED, GREEN, AMBER, PURPLE, GREY = '#2458a6', '#d1495b', '#2a9d6f', '#e08e1b', '#6b4fa0', '#6b7280'
C = [BLUE, RED, GREEN, AMBER, PURPLE]
plt.rcParams.update({'font.size': 11, 'axes.titlesize': 12, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'axes.grid': True, 'grid.alpha': .25,
    'axes.spines.top': False, 'axes.spines.right': False, 'lines.linewidth': 2.1, 'legend.frameon': False, 'figure.facecolor': 'white',
    'figure.constrained_layout.use': True, 'savefig.dpi': 170})
