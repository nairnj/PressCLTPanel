# Calculations for pressing CLT with thickness vsariations

The projects has Python code for all calculations in the paper

    Modeling the Role of Lamella Thickness Variations When Fabricating
        Cross Laminated Timber Panels
    John A. Nairn and Lech Muszynski (2026)

The main project folder has Python code. A separate folder has a Mathematica notebook that was used to derived some equations and complete some plots without need extra software

## Setup

This projects was developed in PyCharm (avaiable free for Mac or PC). If you use the same, the first time you open the project, PyCharm should tell you the project needs to install 'numpy' and 'scipy' libraries. If note, use PyCharm tools to install them.

If you are not using PyCharm, the following command should install all needed libraries for you.

    pip install -r requirements.txt

## Run

If using PyCharm, run using its "Run" command. The output will be to the console pain for the project. Click in that pane to respond to any input requirements.

If not using PyCharm, you can run directly in Python using 

    python main.py

## Output

When you run, you pick calculation to run based on figure number in the paper. By default, the calculations will reproduce paper calculations. By editing parameters at the top on 'main.py', you can change those values before running calculations.

The output is plain text with data for plotting.

## Files
- `utils.py` — calculation functions
- `mathematica/` — derivations and figure plots (Mathematica)

