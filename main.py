# Python code for many calculations in the paper
#   Modeling the Role of Lamella Thickness Variations When Fabricating Cross Laminated Timber Panels
#   By John A. Nairn and Muszynski
#   Wood Science & Technology, submitted December 2026
#
# Most modeling is a single layer and has two styles
#   decoupled - element thickness (gap) and mechanical propertes are independent
#   coupled - mechanical properties of each element is known
# Modeling can treat elements two ways
#   infinite elements - a continuum model and calcuations need numerical integrations
#   discrete elements - randomly generate element thicknesses (gaps) and calculation results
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
#         Paste copied results into a new plotting window. Must have java 8 or newer installed
#      3. Any user - paste all output into a text file, import to spreadsheets software,
#         use that software's plotting options to plot the results. Or export from
#         spreadsheet to your favorite plotting software
#       4. Any user - revise the puthon code to create plots instead of table
#    To distinguish plots in PublishPlot or PublishPlotJ, colors are set in the following order
#      "black", "blue", "red", "darkGreen", "gray", "brown", "magenta", "maroon"
#    Note that all plots in the paper were created using PublishPlot for Mac.

# import utilites module (ad sys)
import utils
import sys

# Default settings
# All calculations use these as needed unless change by user input
#   or coding in each model's block

# Physical Properties
Emean = 1000.       # mean transverse modulus (MPa)
Estd = 300.         # modulus standard deviation (MPa)
Zmean = 0.2         # Gap mean (mm)
Zstd = 0.2          # Gap standard deviation (mm)
H = -1              # 0 <=H < 1 is linear hardening (-1 for elastic)
ey = 0.5            # yield strain (%)
ell = 40.           # Max element thickness

# Distibution (only applies to Figs 3, 6, 8, 9)
distribution = 0    # 0 for log normal, 1 for normal

# Modeling Panel properties
nlayers = 1         # Number of layers in panel
elements = 18       # Number of discrete elements
reps = 3            # Reps of random calculations
coupled = 0         # 0 decoupled or 1 coupled

# Output options
layerOut = 3        # output cdf and area (bit 1) and/or pressure (bit 2)
panelOut = 0        # output panel area fraction vs pressure (bit 1) and/or pressure (bit 2)
pToPlot = 2.5       # max pressure to plot for panelOut options only (MPa)
npts = 100          # number of points in plot for panelOut only and some infinitie element models

# Which calculation bassed on figure in paper
print("\nCalculations for modeling timber thickness variations in CLT layers and panels")
print("   by Nairn and Muszynski, 2026")

# figure number for calculations
fig = utils.ask_number("\nCalculations for which model (by figure number 2-9): ",  kind=int)
title = None
msg = None

if fig == 2:
    title = "linear elastic, decoupled, infinite elements"
    print("\nNote: Mathematica can output all of figure 2 in one command")
    print("      This code gets results for one set of parameters")
    prmpt = "Modulus mean (MPa) [default " + str(Emean) + "]: "
    Emean = utils.ask_number(prmpt,Emean)
    prmpt = "Gap size mean (mm) [default " + str(Zmean) + "]: "
    Zmean = utils.ask_number(prmpt,Zmean)
    prmpt = "Gap size standard deviation (mm) [default " + str(Zstd) + "]: "
    Zstd = utils.ask_number(prmpt,Zstd)
    prmpt = "Element thickness (mm) [default " + str(ell) + "]: "
    ell = utils.ask_number(prmpt, default=ell)

    # set parameters needed
    print("\nModel for Fig. "+str(fig)+"\n   "+title)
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
    elements = utils.ask_number("\nNumber of elements in the layer: ",  kind=int)
    reps = utils.ask_number("Number of replicates: ",  kind=int)
    title = "linear elastic, decoupled, discrete elements"
    layerOut = utils.ask_number("Plot area (1), pressure (2), or both (3) [default 3]: ", 3,  int)
    if layerOut < 1 or layerOut>3:
        layerOut = 3
    # make sure these set to this model
    nlayers = 1
    coupled = 0
    H = -1

elif fig == 4:
    title = "Upper and lower bounds, infinite elements (moduli and phi*)"
    print("\nNote: Mathematica can output all of figure 4 in one command")
    print("      This code gets results for one set of parameters")
    prmpt = "Modulus mean (MPa) [default " + str(Emean) + "]: "
    Emean = utils.ask_number(prmpt,Emean)
    prmpt = "Modulus standard deviation (MPa) [default " + str(Estd) + "]: "
    Estd = utils.ask_number(prmpt,Estd)
    prmpt = "Gap size mean (mm) [default " + str(Zmean) + "]: "
    Zmean = utils.ask_number(prmpt,Zmean)
    prmpt = "Gap size standard deviation (mm) [default " + str(Zstd) + "]: "
    Zstd = utils.ask_number(prmpt,Zstd)
    maxGap = 3.*Zmean

    # set parameeters
    print("\nModel for Fig. " + str(fig) + "\n   " + title)
    utils.SetLimits(npts, pToPlot)
    utils.StatsArgs(ell, Emean, Estd, Zmean, Zstd, distribution)
    print("\nCopy from below this line to before 'Process finished...' line")

    # calculations
    utils.FindBoundsPrelim(maxGap)
    sys.exit()

elif fig == 5:
    title = "Upper and lower bounds, infinite elements (pressure and area)"
    print("\nNote: Mathematica can output all of figure 5 in one command (but is slow)")
    print("      This code gets results for one set of parameters (and is fast)")
    prmpt = "Modulus mean (MPa) [default " + str(Emean) + "]: "
    Emean = utils.ask_number(prmpt,Emean)
    prmpt = "Modulus standard deviation (MPa) [default " + str(Estd) + "]: "
    Estd = utils.ask_number(prmpt,Estd)
    prmpt = "Gap size mean (mm) [default " + str(Zmean) + "]: "
    Zmean = utils.ask_number(prmpt,Zmean)
    prmpt = "Gap size standard deviation (mm) [default " + str(Zstd) + "]: "
    Zstd = utils.ask_number(prmpt,Zstd)
    prmpt = "Element thickness (mm) [default " + str(ell) + "]: "
    ell = utils.ask_number(prmpt, default=ell)
    maxDeflection = 2.*Zmean

    # set parameeters
    print("\nModel for Fig. " + str(fig) + "\n   " + title)
    utils.SetLimits(npts, pToPlot)
    utils.StatsArgs(ell, Emean, Estd, Zmean, Zstd, distribution)
    print("\nCopy from below this line to before 'Process finished...' line")

    # calculations
    utils.FindBounds(maxDeflection)
    sys.exit()

elif fig == 6:
    title = "linear elastic, coupled, discrete elements"
    elements = utils.ask_number("\nNumber of elements in the layer: ",  kind=int)
    reps = utils.ask_number("Number of replicates: ",  kind=int)
    layerOut = utils.ask_number("Plot area (1), pressure (2), or both(3) [defsult 3]: ", 3, int)
    if layerOut < 1 or layerOut > 3:
        layerOut = 3
    # make sure these set to this model
    nlayers = 1
    coupled = 1
    H = -1

elif fig == 7:
    title = "Linear hardening, decoupled, infinite elements"
    print("\nNote: See Mathematica notes for symbolic evaluations")
    print("      This code gets results for one set of parameters")
    prmpt = "Modulus mean (MPa) [default " + str(Emean) + "]: "
    Emean = utils.ask_number(prmpt,Emean)
    prmpt = "Gap size mean (mm) [default " + str(Zmean) + "]: "
    Zmean = utils.ask_number(prmpt,Zmean)
    prmpt = "Gap size standard deviation (mm) [default " + str(Zstd) + "]: "
    Zstd = utils.ask_number(prmpt,Zstd)
    prmpt = "Element thickness (mm) [default " + str(ell) + "]: "
    ell = utils.ask_number(prmpt, default=ell)
    H = utils.ask_number("Linear hardening parameter (0 to 1): ")
    if H>1.:
        H = 1.
    ey = utils.ask_number("Yield strina (%) [default " + str(ey) + "]:  ",ey)

    # set parameters needed
    print("\nModel for Fig. "+str(fig)+"\n   "+title)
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
    H = utils.ask_number("\nLinear hardening parameter (0 to 1): ")
    if H>1.:
        H = 1.
    ey = utils.ask_number("Yield strina (%) [default " + str(ey) + "]:  ",ey)
    elements = utils.ask_number("Number of elements in the layer: ",  kind=int)
    reps = utils.ask_number("Number of replicates: ",  kind=int)
    layerOut = utils.ask_number("Plot area (1), pressure (2), or both (3) [defult 3]: ",  3, int)
    if layerOut < 1 or layerOut>3:
        layerOut = 3
    # make sure these set to this mode
    nlayers = 1
    coupled = 0

elif fig == 9:
    nlayers = utils.ask_number("\nNumber of layers in the panel: ",  kind=int)
    elements = utils.ask_number("Number of elements in each layer: ",  kind=int)
    reps = utils.ask_number("Number of replicates: ",  kind=int)
    print("Plot results for each layer (0 = none, 1 = cdf/area, 2 = pressure, 3 = both")
    layerOut = utils.ask_number("   Layer output option (0 to 3) [default 0]: ",  0, int)
    if layerOut < 0 or layerOut>3:
        layerOut = 0
    panelOut = utils.ask_number("Plot panel area (1), pressure (2), or both (3) [default 3]: ",  3, int)
    if panelOut < 1 or panelOut>3:
        panelOut = 3
    coupled = 1
    H = -1
    title = "Linear elastic, coupled, discrete elements, "+str(nlayers)+" layer panel"

else:
    print("\nModel for Fig. "+str(fig)+" is not a valid model/figure number")
    sys.exit()

# Output of result
print("\nModel for Fig. "+str(fig)+"\n   "+title)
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
