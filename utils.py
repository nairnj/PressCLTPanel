import numpy as np
import sys
import math
from scipy.integrate import quad, cumulative_trapezoid
from scipy.special import erfc

# global variables

# Plot points and max pressure
npts = 100
pToPlot = 2.5

nlayers = 1
elements = 10
coupled = 0

# for output
verbose = [0, 0, 0, 1, 0]
clrs = ["black", "blue", "red", "darkGreen", "gray", "brown", "magenta", "maroon"]
cindx = 0

# log normal parameters
distribution = 0        # 0 = ln norma, other = normal
ell = 40.
Zmedian = None
lnZmedian = 2.
muZ = .02
Emean = 1000.
Emedia = None
lnEmedian = 1000.
muE = 300.
tmean = 40.
tstd = .02
bound = -1.

H = 1
ey = 0.5
eyell = ey*ell/100.

# plot settings, but only used in panel plots
#num is number of points for panel plots
# pmax is maximum pressure to plot, but only for panel plots
def SetLimits(num, pmax):
    global npts, pToPlot
    npts = num
    pToPlot = pmax


# Get next color and advance the index
def NextColor():
    global cindx
    nextClr = clrs[cindx]
    cindx += 1
    if cindx >= len(clrs):
        cindx = 0
    return nextClr


def ask_number(prompt, default=None, kind=float):
    while True:
        text = input(prompt).strip()
        if text == "" and default is not None:
            return default
        try:
            return kind(text)
        except ValueError:
            print("Please enter a number.")


# output
# 0: compare to one command pressure
# 1: compare to incremental phi and pressure
# 2: monitor extending each panel to maxX
# 3: plot phi and pressure for each layer
# 4: plot panel pressure and area fraction vs pressure
def SetOuput(p1,p2,d1=0, d2=0, d3=0):
    global verbose
    verbose[0] = d1
    verbose[1] = d2
    verbose[2] = d3
    verbose[3] = p1
    verbose[4] = p2


# Call after StatsArg so ell is defined
def SetDetails(nlayersIn, repsIn, elementsIn, coupledIn, Hin, eyIn):
    global nlayers, reps, elements, coupled, H, ey
    nlayers = nlayersIn
    reps = repsIn
    elements = elementsIn
    coupled = coupledIn
    H = Hin
    ey = eyIn
    eyell = ey*ell/100

    print("\nCalculation Parameters")
    print("  Calculations for "+str(nlayers)+" layer(s) with "+str(elements)+" elements each")
    if coupled == 0:
        print("  Decoupled model")
    else:
        print("  Coupled model")
    print("  Replicates: "+str(reps))
    if 0 <=H < 1:
        print("  Linear hardening H: " + str(H) + " yielding at " + str(ey) + "%")


def StatsArgs(Lmax, EmeanIn, Estd, Zmean, Zstd, dist):
    global Emean, lnEmedian, muE, lnZmedian, muZ, ell
    global tmean, tstd, distibution, Emedian, Zmedian

    # element max length
    ell = Lmax

    # calculate log normal paremters
    Emean = EmeanIn
    Ecov = Estd / Emean
    Emedian = Emean / math.sqrt(1. + Ecov * Ecov)
    lnEmedian = math.log(Emedian)
    muE = math.sqrt(math.log(1. + Ecov * Ecov))

    Zcov = Zstd / Zmean
    Zmedian = Zmean / math.sqrt(1. + Zcov * Zcov)
    lnZmedian = math.log(Zmedian)
    muZ = math.sqrt(math.log(1. + Zcov * Zcov))

    # for normal distibution
    tstd = Zstd
    tmean = ell-2*Zstd

    # print statistics
    distribution = dist
    print("\nStatistical Parameters")
    print("  E mean " + str(Emean) + " stddev = " + str(Estd))
    if distribution == 0:
        print("    median " + str(Emedian) + " mu = " + str(muE))
        print("  Z mean " + str(Zmean) + " stddev = " + str(Zstd))
        print("    median " + str(Zmedian) + " mu = " + str(muZ))
    else:
        print("  t mean " + str(tmean) + " stddev = " + str(tstd))


# Calculate one random panel with current lettings
def PanelCalcs():
    # assemble lists for the layers
    layerX = []  # always gaps
    layerXP = []  # pressure points, varies when nonlinear
    layerP = []
    layerPhi = []
    layerMean = []

    # -------------------------------------------------------------
    # process each layer saving results and finding maxX and maxP
    # among all layers
    # -------------------------------------------------------------
    maxX = 0.
    minP = 1.e6
    for i in range(nlayers):
        # log normal gaps sorted and starting at zero (end with elements length)
        gaps = np.concatenate(([0.], np.random.lognormal(lnZmedian, muZ, elements - 1)))
        gaps.sort()

        # random moduli (not sorted) (equal areas here)
        if coupled > 0:
            mods = np.random.lognormal(lnEmedian, muE, elements)
        else:
            mods = np.array(np.ones(elements) * Emean)
        lmean = np.mean(mods)

        # Plateau between gap(i) and gap(i+1)
        phis = np.sum(np.tril(np.ones([elements, elements]) * mods / (elements * lmean)), 1)

        # integrate Phi to get pressure
        if H < 0 or H >= 1:
            # linear elastic elements
            steps = np.concatenate(([0], (gaps[1:] - gaps[:-1]) * phis[:-1]))
            pressure = np.sum(np.tril(np.ones([elements, elements]) * steps * lmean / ell), 1)
            px = gaps

        else:
            # H will be between 0 and 1
            pxnl = [0.]
            pnl = [0.]
            # subdivide each gap
            numx = 10 * elements
            if numx < 300:
                numx = 400
            xstep = gaps[-1] / float(numx)
            yieldj = 0  # first not yield
            for zi in range(1, elements):
                if gaps[zi] <= eyell:
                    # elastic up to gaps[zi]
                    dpdx = lmean * phis[zi] / ell
                    pnl.append(pnl[-1] + dpdx * (gaps[zi] - gaps[zi - 1]))
                    pxnl.append(gaps[zi])
                else:
                    # subdivide gaps[zi-1] to gaps[zi] into x space by xstep
                    nextX = gaps[zi - 1]
                    while nextX < gaps[zi]:
                        nextX += xstep
                        dx = xstep
                        if nextX >= gaps[zi]:
                            # if passes next gap, truncate to reach it
                            dx -= nextX - gaps[zi]
                            nextX = gaps[zi]
                        # find yielded elements (yiel
                        while gaps[yieldj] + eyell <= nextX:
                            yieldj += 1
                        dpdx = lmean * phis[zi] / ell
                        if yieldj > 0:
                            dpdx -= (1. - H) * phis[yieldj - 1] * lmean / ell
                        pnl.append(pnl[-1] + dpdx * dx)
                        pxnl.append(nextX)

            # reached last gap, continue until it yields and then one
            # when all elements yield
            if gaps[-1] > eyell:
                # only extend if had some plasticity
                nextX = gaps[-1]
                while nextX < gaps[-1] + eyell:
                    nextX += xstep
                    if nextX >= gaps[-1] + eyell:
                        # means all have yielded
                        yieldj = elements
                    else:
                        # means an unyielded
                        while gaps[yieldj] + eyell <= nextX:
                            yieldj += 1
                    dpdx = lmean / ell  # last phis = 1
                    if yieldj > 0:
                        dpdx -= (1. - H) * phis[yieldj - 1] * lmean / ell
                    pnl.append(pnl[-1] + dpdx * xstep)
                    pxnl.append(nextX)
                    # if all yield, can proceed to plastic extension
                    if yieldj >= elements:
                        break

                # now all are yield
                dx = 0.2 * nextX
                pnl.append(pnl[-1] + lmean * H * dx / ell)
                pxnl.append(nextX + dx)

            # load into layer properties
            pressure = np.array(pnl)
            px = np.array(pxnl)

        # debugging code to check methods (only for linear elastic elements though)
        if verbose[0] == 1:
            steps = np.concatenate(([0], gaps[1:] - gaps[:-1]))[:, np.newaxis]
            kernal = np.ones([elements, elements]) * steps * mods / (elements * ell)
            pone = np.cumsum(np.sum(np.tril(kernal, -1), 1))
            print("pone diff=" + str(pressure - pone))

        # compare to increments for linear elastic only
        if verbose[1] == 1:
            phiinc = [float(mods[0]) / (elements * lmean)]
            pinc = [0.]
            for ii in range(1, elements):
                pinc.append(pinc[-1] + (lmean * phiinc[-1] / ell) * float(gaps[ii] - gaps[ii - 1]))
                phiinc.append(phiinc[-1] + mods[ii] / (elements * lmean))
            print("phiinc diff=" + str(phis - np.array(phiinc)))
            print("pinc diff=" + str(pressure - np.array(pinc)))

        # layer i has P vs px and phi vs gaps
        layerX.append(gaps)
        layerXP.append(px)
        layerP.append(pressure)
        layerPhi.append(phis)
        layerMean.append(lmean)

        # are there new maxima
        if px[-1] > maxX:
            maxX = px[-1]
        if pressure[-1] < minP:
            minP = pressure[-1]

    # Report limits (if asked)
    if verbose[2] == 1:
        print("Generated " + str(nlayers) + " layers")
        print("   max deformation = " + str(maxX))
        print("   min pressure = " + str(minP))

    # -------------------------------------------------------------
    # now have completed all layers
    # if doing panel calcs, extend pressure to pToPlot
    # extend any that did not reach maxX to maxX
    # extend Phi at 1, and pressure use layer mean and plastic limit
    # note that does nothing if only 1 layer
    # -------------------------------------------------------------

    # first adjust pressure, but only if plotting panel properties
    if verbose[4] > 0:
        minP = 1.01 * pToPlot  # slightly higher to avoid round-off error
        for i in range(nlayers):
            pmax = layerP[i][-1]
            if pmax < minP:
                # pressure, possibly plastic limit
                dpdx = layerMean[i] / ell
                if 0 <= H < 1:
                    dpdx *= H
                if dpdx <= 0.:
                    sys.exit("Found layer that cannot extend to desired panel plotting pressure")
                newX = layerXP[i][-1] + (minP - pmax) / dpdx
                if newX > maxX:
                    maxX = newX
                layerXP[i] = np.append(layerXP[i], newX)
                layerP[i] = np.append(layerP[i], minP)
                if verbose[2] == 1:
                    print("   layer " + str(i) + " p " + str(pmax) + " to " + str(minP) + " at x = " + str(newX))

        if verbose[2] == 1:
            print("   max deformation now = " + str(maxX))
            print("   min pressure now = " + str(minP))

    # next adjust to same displacement
    for i in range(nlayers):
        # extend p-d to maxX or to
        x0 = layerXP[i][-1]
        if x0 < maxX:
            # pressure, possibly plastic limit
            dp = layerMean[i] * (maxX - x0) / ell
            if 0 <= H < 1:
                dp *= H
            newP = layerP[i][-1] + dp
            layerXP[i] = np.append(layerXP[i], maxX)
            layerP[i] = np.append(layerP[i], newP)
            if verbose[2] == 1:
                print("   layer " + str(i) + " p =  " + str(newP) + " at " + str(maxX))

        # extend phi at
        x0 = layerX[i][-1]
        if x0 < maxX:
            if verbose[2] == 1:
                print("   layer " + str(i) + " phi=1 from " + str(x0) + " to " + str(maxX))
            layerX[i] = np.append(layerX[i], maxX)
            layerPhi[i] = np.append(layerPhi[i], 1)

    # -------------------------------------------------------------
    # Now all layers done and go to same deformation
    # This option prints out layer results for plotting in PublishPlot
    # -------------------------------------------------------------
    if verbose[3] > 0:
        for i in range(nlayers):
            # phi and area fraction (px has gaps abd possible one more)
            if verbose[3] & 1:
                phis = layerPhi[i]
                px = layerX[i]
                print("")
                print("# x value is deformation (mm)")
                if coupled > 0 :
                    print("# phi is modified cummulative distibution function in paper")
                    print("# area is fraction in contact")
                    print("#setColor,"+NextColor()+","+NextColor())
                    print("#setName,phi" + str(i) + ",area" + str(i))
                    print("0,0,0")
                    print("0," + str(phis[0]) + "," + str(1. / elements))
                else:
                    print("# phi is cummulative distibution function = area in contact")
                    print("#setColor,"+NextColor())
                    print("#setName,phi" + str(i))
                    print("0,0")
                    print("0," + str(phis[0]))
                for j in range(1, len(px)):
                    if j < elements:
                        areaj = float(j) / elements
                        areajp1 = areaj + 1. / elements
                    else:
                        areaj = 1.
                        areajp1 = 1.
                    # plot two points for these stair-step functinos
                    if coupled > 0:
                        print(str(px[j]) + "," + str(phis[j - 1]) + "," + str(areaj))
                        print(str(px[j]) + "," + str(phis[j]) + "," + str(areajp1))
                    else:
                        print(str(px[j]) + "," + str(areaj))
                        print(str(px[j]) + "," + str(areajp1))
                        # verify the same (this could be removed)
                        if math.fabs(phis[j]-areajp1) > 1.e-6:
                            print("**** phi is not equal to area in decoupled model")

            # pressure (px may not be on gaps if nonlinear)
            if verbose[3] & 2:
                pressure = layerP[i]
                px = layerXP[i]
                print("")
                print("# x value is panel deformation")
                print("# pressure is layer pressure (MPa)")
                print("#setColor," + NextColor())
                print("#setName,pressure" + str(i))
                for j in range(len(px)):
                    print(str(px[j]) + "," + str(pressure[j]))

    # no panel if 1 layers
    if verbose[4] <= 0:
        return

    # -------------------------------------------------------------
    # Find panel deformation as function of pressure
    # and find area fraction in contact too
    # -------------------------------------------------------------
    plimit = pToPlot
    pressure = [0.]
    panx = [0.]
    amin = [0.]
    pstep = plimit / float(npts - 1)
    # last deformation and gap this layer
    plast = []
    glast = []
    for i in range(nlayers):
        plast.append(0)
        glast.append(0)

    # loop over pressure
    for i in range(npts - 1):
        nextP = pressure[-1] + pstep
        pressure.append(nextP)
        xtot = 0.
        phimin = 1.

        # find x for each layer
        klevel = 0
        for j in range(nlayers):
            # Layer x and p (as numpy arrays)
            px = layerXP[j]
            player = layerP[j]
            for k in range(plast[j], len(player), 1):
                if player[k] > nextP:
                    # pressure between klevel and klevel+1
                    klevel = k - 1
                    plast[j] = klevel
                    break

            # get fraction of interval and then deformation
            fract = (nextP - player[klevel]) / (player[klevel + 1] - player[klevel])
            xlayer = px[klevel] + fract * (px[klevel + 1] - px[klevel])
            xtot += xlayer

            # get area fraction from number of gaps
            # Here klevel means klevel+1 gaps closed
            gaps = layerX[j]
            for k in range(glast[j], len(gaps), 1):
                if gaps[k] > xlayer:
                    # xlayer between k-1 and k
                    glast[j] = k - 1
                    break
            if glast[j] >= elements:
                phi = 1.
            else:
                phi = float(glast[j] + 1) / elements
            if phi < phimin:
                phimin = phi

        # append to panel results
        panx.append(xtot)
        amin.append(phimin)

    # output the results (deformation per layer)
    if verbose[4] & 2:
        print("\n#setColor,"+NextColor())
        print("#setName,Pan_Pressure")
        for i in range(len(panx)):
            print(str(panx[i] / nlayers) + "," + str(pressure[i]))
    if verbose[4] & 1:
        print("\n#setColor"+NextColor())
        print("#setName,Pan_AreaMin")
        for i in range(len(panx)):
            print(str(pressure[i]) + "," + str(amin[i]))


# Cumulative log normal distribution function
def cdf(u):
    if u <= 0.0:
        return 0.0
    return 0.5 * erfc((lnZmedian - np.log(u)) / (muZ * np.sqrt(2.0)))


# pressure for linear elastic element and infinte elements
# is numerically integrates cdf function
def pressureLEI(x):
    if x <= 0.0:
        return 0.0
    result = quad(cdf, 0.0, x, epsabs=0.0, epsrel=1e-10, limit=200)[0]
    return Emean / ell * result


# pressure for linear hardening element and infinte elements
# is numerically integrates cdf function
def pressureNLH(x):
    if x <= 0.0:
        return 0.0
    kink = [x - eyell] if x > eyell else None
    result = quad(lambda u: fp(x - u) * cdf(u), 0.0, x,
                points=kink, epsabs=0.0, epsrel=1e-10, limit=200)[0]
    return Emean / ell * result


# Piecewise slope
def fp(u):
    return 1.0 if u <= eyell else H


# Log normal functions
def pdf(u):
    return (np.exp(-(np.log(u) - lnZmedian)**2 / (2 * muZ**2))
            / (u * muZ * np.sqrt(2 * np.pi)))


# Get lower (bound=1.) or upper (bound=-1.) for modified Phi functions
def gambnd(u):
    if u <= 0.0:
        return 0.0
    return Emedian * (u / Zmedian)**(bound*muE / muZ) * pdf(u) / Emean

def FindBounds(maxDeflection):
    global bound

    # grid of x values
    xs = np.linspace(0.0, maxDeflection, npts)

    # GamStar\ at every grid point: integrate each small interval once, then add up
    bound = 1
    pieces = [quad(gambnd, a, b, epsabs=0.0, epsrel=1e-10)[0]
              for a, b in zip(xs[:-1], xs[1:])]
    gamstar = np.concatenate(([0.0], np.cumsum(pieces)))
    pressLB = Emean / ell * cumulative_trapezoid(gamstar, xs, initial=0.0)

    # GamStar\ at every grid point: integrate each small interval once, then add up
    bound = -1
    pieces = [quad(gambnd, a, b, epsabs=0.0, epsrel=1e-10)[0]
              for a, b in zip(xs[:-1], xs[1:])]
    gamstar = np.concatenate(([0.0], np.cumsum(pieces)))
    pressUB = Emean / ell * cumulative_trapezoid(gamstar, xs, initial=0.0)

    # output and plot
    #for x, p in zip(xs, press):
    #    print(f"{x:.3f}, {p:.6g}")

    print("\n# x is deformation (mm)")
    clr1 = NextColor()
    clr2 = NextColor()
    print("#setColor," + clr1 + "," + clr2)
    print("#setName,pressureLB,pressureUB")
    i = 0
    for x in xs:
        print(f"{x:.3f}, {pressLB[i]:.6g}, {pressUB[i]:.6g}")
        i += 1

    print("\n# x is pressure (MPa)")
    print("#setColor," + clr1 + "," + clr2)
    print("#setName,areaLB,areaUB")
    i = 0
    for x in xs:
        area = cdf(x)
        if pressLB[i] == pressUB[i]:
            print(f"{pressLB[i]:.6g}, {area:.6g}, {area:.6g}")
        else:
            print(f"{pressLB[i]:.6g}, {area:.6g}")
            print(f"{pressUB[i]:.6g},, {area:.6g}")
        i += 1


# Reproduce plots for figure 4 in paper
def FindBoundsPrelim(maxGap):
    global bound

    # grid of x values
    xs = np.linspace(0.0, maxGap, npts)

    print("\n# x is gap spacing (mm)")
    clr1 = NextColor()
    clr2 = NextColor()
    clr3 = NextColor()
    print("#setColor," + clr1 + "," + clr2 + "," + clr3)
    print("#setName,E_LB,E_UB,Emean")
    for i in range(npts-1):
        x = xs[i+1]
        ufract = (x/Zmedian)**(muE/muZ)
        ELB = Emedian*ufract
        EUB = Emedian/ufract
        print(f"{x:.3f}, {ELB:.2f}, {EUB:.2f}, {Emean:.2f}")

    # LB phi*
    bound = 1
    pieces = [quad(gambnd, a, b, epsabs=0.0, epsrel=1e-10)[0]
              for a, b in zip(xs[:-1], xs[1:])]
    gamLB = np.concatenate(([0.0], np.cumsum(pieces)))

    # UB phi*
    bound = -1
    pieces = [quad(gambnd, a, b, epsabs=0.0, epsrel=1e-10)[0]
              for a, b in zip(xs[:-1], xs[1:])]
    gamUB = np.concatenate(([0.0], np.cumsum(pieces)))

    print("\n# x is gap spacing (mm)")
    print("#setColor," + clr1 + "," + clr2 + "," + clr3)
    print("#setName,Phi*_LB,Phi*UB_UB,Phi")
    for i in range(npts):
        print(f"{xs[i]:.3f}, {gamLB[i]:.4f}, {gamUB[i]:.4f}, {cdf(xs[i]):.4f}")
