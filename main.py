# Python code for many calculations in the paper
#   Modeling the Role of Lamella Thickness Variations When Fabricating Cross Laminated Timber Panels
#   By John A. Nairn and Muszynski
#   Wood Science & Technology, submitted December 2026
#
# Most modeling is a single layer and has two styles
#   decoupled - element thickness (gap) and mechanical propertes are independent
#   coupled - mechanical properties of each element is known
# Modeling can treat elements two ways
#   infinite elements - a continuum model and most calculations are in Mathematica notebook
#   discrete elements - randomly generate element thicknesses (gaps), most calculations in this code
# Layers vs Panels
#   most calculations are for single layer. Figure 9 has one approach to modeling
#   multilayer panels
#
# Running calculations
#   Click to run the code (development was done in PyCharm, click its run arrow)
#   Respond to prompts (in PyCharm, click in console area to respond to prompts)
#
# Output is a series of tables. You can copy and paste all text from below the
#    "Copy from..." line to just before the "Process finished..." line.
#    The options to plot the results are:
#      1. Mac User: paste all into PublishPlot (available on the Mac App Store).
#         Each block provides a separate plot. Lines beginning in '#' are comments
#         about the table or PublishPlot plotting command (e.g., setColor or setName).
#      2. For Windows users - the included PublishPlotJ.jar replicates most of PublishPlot.
#         Paste copied results into a new plotting window. Must have java 8 or newer isntalled
#      3. Any user - paste all output into a text file, import to spreadsheets software,
#         use that software's plotting options to plot the results. Or export from
#         spreadsheet to your favorite plotting software
#    To distinguish plots in PublishPlot or PublishPlotJ, colors are set in the following order
#      "black", "blue", "red", "darkGreen", "gray", "brown", "magenta", "maroon"
#    Note that all plots in the paper were created using PutblishPlot for Mac.

# import utilites module (ad sys)
import utils
import sys

# Default settings

# Physical Properties
Emean = 1000.       # mean transverse modulus (MPa)
Estd = 300.         # modulus standard deviation (MPa)
Zmean = 0.2         # Gap mean (mm)
Zstd = 0.2          # Gap standard deviation (mm)
H = -1              # 0 <=H < 1 is linear hardening (-1 for elastic)
ey = 0.5            # yeild strain (%)

# Distibution (only applies to Figs 3, 6, 8, 9)
distribution = 0    # 0 for log normal, 1 for normal

# Panel properties
nlayers = 1         # Number of layers in panel
ell = 40.           # Max element thickness
elements = 18       # Number of discrete elements

# Modeling properties
reps = 3            # Reps of random calculations
coupled = 0         # 0 decoupled or 1 coupled

# Output styles 0 = no output
layerOut = 3        # output cdf and area (bit 1) and/or pressure (bit 2)
panelOut = 0        # output panel area fraction vs pressure (bit 1) and/or pressure (bit 2)
pToPlot = 2.5       # max pressure to plot for panelOut only (MPa)
npts = 100          # number of points in plot for panelOut only

# Which calculation bassed on figure in paper
print("\nCalculations for modeling timber thickness variations in CLT layers and panels")
print("   by Nairn and Muszynski, 2026")

# figure number for calculations
fig = utils.ask_number("\nCalculations for whih figure [1-9]: ",  kind=int)
title = None
msg = None

if fig == 1:
    title = "Graphics illustrating the model geometry"
    msg = "No calclations for this figure"

elif fig == 2:
    title = "linear elastic, decoupled, infinite elements"
    print("\nNote: Mathematica can output all of figure 2 in one command")
    print("      This code gets results for one set of parameters")
    Emean = utils.ask_number("Modulus mean (MPa): ")
    Zmean = utils.ask_number("Gap size mean (mm): ")
    Zstd = utils.ask_number("Gap size standard deviation (mm): ")

    # set parameters needed
    print(title)
    utils.StatsArgs(ell, Emean, Estd, Zmean, Zstd,0)
    utils.SetLimits(npts, pToPlot)
    print("\nCopy from below this line to before 'Process finished...' line")

    # Pressure plots
    print("\n#setColor,"+utils.NextColor())
    print("#setName,pressure")
    step = (1.5*Zmean)/float(npts-1)
    xs = [i * step for i in range(npts)]
    pcalc = []
    for x in xs:
        press = utils.pressureLEI(x)
        pcalc.append(press)
        print(f"{x:.3f}, {press:.6g}")

    # Cross plot for area in contact
    print("\n#setColor," + utils.NextColor())
    print("#setName,area")
    i = 0
    for x in xs:
        print(f"{pcalc[i]:.6g}, {utils.cdf(x):.6g}")
        i += 1
    sys.exit()

elif fig == 3:
    elements = utils.ask_number("Number of elements in the layer: ",  kind=int)
    reps = utils.ask_number("Number of replicates: ",  kind=int)
    title = "linear elastic, decoupled, discrete elements"
    layerOut = utils.ask_number("Plot area (1), pressure (2), or both(3)): ",  kind=int)
    if layerOut < 1:
        layerOut = 3
    # make sure these set to this model
    nlayers = 1
    coupled = 0
    H = -1

elif fig == 4 or fig == 5:
    title = "Upper and lower bounds, infinite elements"
    msg = "See Mathematica notes for symbolic evaluations (some are slow)"

elif fig == 6:
    title = "linear elastic, coupled, discrete elements"
    elements = utils.ask_number("Number of elements in the layer: ",  kind=int)
    reps = utils.ask_number("Number of replicates: ",  kind=int)
    layerOut = utils.ask_number("Plot area (1), pressure (2), or both(3)): ",  kind=int)
    if layerOut < 1:
        layerOut = 3
    # make sure these set to this mode
    nlayers = 1
    coupled = 1
    H = -1

elif fig == 7:
    title = "Linear hardening, decoupled, infinite elements"
    print("\nNote: See Mathematica notes for symbolic evaluations")
    print("      This code gets results for one set of parameters")
    Emean = utils.ask_number("Modulus mean (MPa): ")
    Zmean = utils.ask_number("Gap size mean (mm): ")
    Zstd = utils.ask_number("Gap size standard deviation (mm): ")
    H = utils.ask_number("Linear hardeing parameter [0 to 1]: ")
    if H>1.:
        H = 1.
    ey = utils.ask_number("Yield strina (%): ")

    # set parameters needed
    print(title)
    utils.StatsArgs(ell, Emean, Estd, Zmean, Zstd,0)
    utils.SetDetails(1, 1, 18, 0, H, ey)
    utils.SetLimits(npts, pToPlot)
    print("\nCopy from below this line to before 'Process finished...' line")

    # Pressure plots
    print("\n#setColor,"+utils.NextColor())
    print("#setName,pressure")
    step = (.03*ey*ell)/float(npts-1)
    xs = [i * step for i in range(npts)]
    pcalc = []
    for x in xs:
        press = utils.pressureNLH(x)
        pcalc.append(press)
        print(f"{x:.3f}, {press:.6g}")

    # Cross plot for area in contact
    print("\n#setColor," + utils.NextColor())
    print("#setName,area")
    i = 0
    for x in xs:
        print(f"{pcalc[i]:.6g}, {utils.cdf(x):.6g}")
        i += 1
    sys.exit()

elif fig == 8:
    title = "Linear hardening, decoupled, discrete elements"
    H = utils.ask_number("Linear hardening parameter [0 to 1]: ")
    ey = utils.ask_number("Yield strain (in %): ")
    elements = utils.ask_number("Number of elements in the layer: ",  kind=int)
    reps = utils.ask_number("Number of replicates: ",  kind=int)
    layerOut = utils.ask_number("Plot area (1), pressure (2), or both(3)): ",  kind=int)
    if layerOut < 1:
        layerOut = 3
    # make sure these set to this mode
    nlayers = 1
    coupled = 0

elif fig == 9:
    nlayers = utils.ask_number("Number of layers in the panel: ",  kind=int)
    elements = utils.ask_number("Number of elements in each layer: ",  kind=int)
    reps = utils.ask_number("Number of replicates: ",  kind=int)
    print("Plot resuts for each layer (0 = no, 1 = cdf/area, 2 = pressure, 2 = both")
    layerOut = utils.ask_number("   Layer output options [0 to 3]: ",  kind=int)
    if layerOut < 0:
        layerOut = 0
    panelOut = utils.ask_number("Plot panel area (1), pressure (2), or both(3)): ",  kind=int)
    if panelOut < 1:
        panelOut = 3
    coupled = 0
    title = "Linear elastic, coupled, discrete elements, "+str(nlayers)+" layer panel"

else:
    print("\nFIGURE "+str(fig)+" is not a valid figure number")
    sys.exit()

# Output of result
print("\nFIGURE "+str(fig)+"\n   "+title)
if msg:
    print("   "+msg)
    sys.exit()

# Set panel properties and type of model
utils.SetDetails(nlayers, reps, elements, coupled, H, ey)

# Set panel properties (only needed for fig = 9)
utils.SetLimits(npts, pToPlot)

# calculate log normal parameters for material properties
utils.StatsArgs(ell, Emean, Estd, Zmean, Zstd, distribution)

# set output style
utils.SetOuput(layerOut, panelOut)

# panel calculations repeated reps times
print("\nCopy from below this line to before 'Process finished...' line")
for rep in range(reps):
    utils.PanelCalcs()
