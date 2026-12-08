# Modeling Pressure and Contact Area When Pressing Cross-Laminated Timber Layers

The projects has python code for all calculations in the paper

> Modeling the Role of Lamella Thickness Variations When Fabricating
> Cross Laminated Timber Panels
> 
> By: [John A. Nairn](https://www.cof.orst.edu/cof/wse/faculty/Nairn/) and Lech Muszynski (2026)

This paper has been submitted to Wood Science & Technology. If accepted (there or elsewhere), a link to the published paper will be added to this "ReadMe" file.

The main project folder has python code. A "mathematica" folder has a Mathematica notebook that was used to derive some equations for the paper and to calculate results for some of the plots.

## Setup python

This project was developed in [PyCharm](https://www.jetbrains.com/pycharm/) (avaiable free for Mac or PC). If you use the same IDE, the first time you open the project, PyCharm should tell you the project needs to install `numpy` and `scipy` libraries. If not, use PyCharm tools to install them into this project's environment.

If you are not using PyCharm, the following command should install all needed libraries for you.

    pip install -r requirements.txt

## Run python code

If using PyCharm, run using its "Run" command. The output will be to the console pane for the project. Click in that pane to respond to any input requirements.

If not using PyCharm, you can run directly in python using 

    python main.py

When the code runs, it first asks which calculations to run. The calculation options are based on the figures in the paper. Enter figure number for the desired calculation. If you do not have a copy of the paper for references, the calculations done for each one are described in this project's <a href="https://github.com/nairnj/PressCLTPanel/wiki">Wiki</a> (see calculation list by number in the index of wiki pages).

Each option may ask for more input. When all input is done, the calculations will be run and results printed to the console as explained in the next section.

The provided code reproduces calculations given in the paper figures. The code, however, can extend to any other parameters relevant to your experimental or plant process conditions. To learn how to run the models in the paper with different parameters, visit the <a href="https://github.com/nairnj/PressCLTPanel/wiki">Home</a> page of this project's wiki pages.

## Tabular Output

All python calculations are output as a series of tables to be plotted. Each table starts with command lines such as:

    #setColor,black
    #setName,pressure

These lines are followed by series of lines with comma-separated values starting with x value followed by one or more y values. If output has more than one plot, the output will have multiple tables separated by blank lines.

The easiest way to plot the results is to copy from after line starting in "Copy from..." to just above the line starting in "Process finished..." and then paste into a plot window in the Mac App [PublishPlot](https://apps.apple.com/us/app/publishplot/id550861158?mt=12) (available on the Mac App Store). All plots in the above paper were created and annotated using PublishPlot.

If you are using a PC (or do not want to purchase PublishPlot), you can alternatively paste the coped tables into PublishPlotJ. A Java jar file for the PublishPlotJ Java app is included in the `software `folder. It has fewer features than PublishPlot but can plot all output results from this project.

**Note**: Mathematica tables are output as {{x1,y1},{x2,y2},...{xn,yn}} and each data point can have multiple y values for multiple plots. You can copy and paste such Mathematica tables to a plot window in either PublishPlot or PublishPlotJ to plot all values in that table. You can use this feature to plots tables in the provided `MathModeling.nb` (or `MathModeling.pdf version) file to plot them. Anyone that uses Mathematica for other work can similarly plot tables of output using plotting software in this project. Once in PublishPlot (or PublishPlotJ), it is easier to annotate and export the plots than doing the same in Mathematica. The term "Publish" in the titles is because those apps are designed to create plots ready for publication. Mathematica (or Excel) plots typically need much customization to reach publication quality results.

If you prefer to use different plotting tools, you can paste all output into a text file, import that file to spreadsheet software or other plotting software, and then plot with other tools. The software you chose will need to support import of comma-separated values and handle (or ignore) command lines starting in "#" at the start of each table.

## Project Files

The key files in this project are as follows:

- `main.py` — main python source code
- `utils.py` — calculation functions
- `mathematica/`
    - `MathModeling.nb` - Mathematica notebook with derivations and output for some plots (opens in the free [Wolfram Player](https://www.wolfram.com/player/))
    - `MathModeling.pdf` - Print out of the MathModeling.nb with evaluations for some plots in the paper.
- `software`
    - `PublishPlotJ.jar` - Java jar file to support python code output and Methematica tables. You need Java 8 or newer installed on your computer.

