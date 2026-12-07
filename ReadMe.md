# Modeling for Pressing CLT Panels with Timber Thickness Variations

The projects has python code for all calculations in the paper

> Modeling the Role of Lamella Thickness Variations When Fabricating
> Cross Laminated Timber Panels
> 
> By: [John A. Nairn](https://www.cof.orst.edu/cof/wse/faculty/Nairn/) and Lech Muszynski (2026)

The main project folder has python code. A separate folder has a Mathematica notebook that was used to derived some equations for the paper and to calculate results for some of the plots.

## Setup

This project was developed in [PyCharm](https://www.jetbrains.com/pycharm/) (avaiable free for Mac or PC). If you use the same IDE, the first time you open the project, PyCharm should tell you the project needs to install `numpy` and `scipy` libraries. If not, use PyCharm tools to install them into this project's environment.

If you are not using PyCharm, the following command should install all needed libraries for you.

    pip install -r requirements.txt

## Run

If using PyCharm, run using its "Run" command. The output will be to the console pane for the project. Click in that pane to respond to any input requirements.

If not using PyCharm, you can run directly in Python using 

    python main.py

When the code runs, it first asks which calculations to run. The calculation options are based on the figures in the paper. Enter figure number for the desired calculation.

Each options may asked for more input. When all input is done, the calculations will be run and results printed to the console as explained in the next section.

Besides the input parameters requested in the current code, you can change other parameters as well. The most common need is to change the mechanical properties for the timber elements. You can change them by setting `Emean` and `Estd` for mean and standard deviation of the transverse modulus for the timber. See comments in the python code for other parameters that can be changed. By default, the calculations will reproduce paper calculations.

## Tabular Output

All python calculations are output as a series of tables to be plotted. Each table starts with two command lines:

    #setColor,black
    #setName,pressure

These lines are followed by series of lines with comma-separated values with starting with x value followed by one or more y values. If output has more than one plot, the multiple tables are separated by blank lines.

The easiest way to plot the results is from after line starting in "Copy from below this line..." to just above the line starting in "Process finished..." and then paste into a plot window in the Mac App [PublishPlot](https://apps.apple.com/us/app/publishplot/id550861158?mt=12) (available on the Mac App Store). All plots in the paper were created and annotated using PublishPlot.

If you are using a PC (or do not want to purchase PublishPlot), you can alternative paste the coped tables into PublishPlotJ. A Java jar file for PublishPlotJ is included in the software folder.

**Note**: Mathematica tables are output as {{x1,y1},{x2,y2},...{xn,yn}} and each data point can have multiple y values. You can also copy and paste Mathematica papers to a plot window in either PublishPlot or PublishPlotJ to plot all values in that table.

## Project Files
- `utils.py` — calculation functions
- `mathematica/`
    - `MathModeling.nb` - Mathematica notebook with derivations and output for some plots (opens in the free [Wolfram Player](https://www.wolfram.com/player/))
    - `MathModeling.pdf` - Print out of the MathModeling.nb with evaluations for some plots in the paper.
- `software`
    - `PublishPlotJ.jar` - Java jar fill to support python code output and Methematica tables. You need Java 8 or newer installed on your computer.

