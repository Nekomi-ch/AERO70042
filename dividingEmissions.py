import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import cartopy.crs as ccrs
import cartopy.feature as cfeature

def calcWaypoints(start, end, N):
    #Turn them into phi and lambdas (phi: N to S)
    phi1 = start[0] * np.pi / 180
    lambda1 = start[1] * np.pi / 180
    phi2 = end[0] * np.pi / 180
    lambda2 = end[1] * np.pi / 180

    earthR = 6371 #km
    distance = earthR * np.acos( np.sin(phi1) * np.sin(phi2) + np.cos(phi1) * np.cos(phi2) * np.cos(np.absolute(lambda2-lambda1)))

    lambda12 = lambda2 - lambda1
    alpha1 = np.arctan2( (np.cos(phi2) * np.sin(lambda12)) , (np.cos(phi1) * np.sin(phi2) - np.sin(phi1) * np.cos(phi2) * np.cos(lambda12)) )
    alpha2 = np.arctan2( (np.cos(phi1) * np.sin(lambda12)) , (-np.cos(phi2) * np.sin(phi1) + np.sin(phi2) * np.cos(phi1) * np.cos(lambda12)) )
    sigma12t = np.sqrt(np.power((np.cos(phi1) * np.sin(phi2) - np.sin(phi1) * np.cos(phi2) * np.cos(lambda12)),2) + np.power((np.cos(phi2) * np.sin(lambda12)),2))
    sigma12b = np.sin(phi1) * np.sin(phi2) + np.cos(phi1) * np.cos(phi2) * np.cos(lambda12)
    sigma12 = np.arctan(sigma12t/sigma12b)

    alpha0t = np.sin(alpha1)*np.cos(phi1)
    alpha0b = np.sqrt(np.power(np.cos(alpha1),2) + np.power(np.sin(alpha1)*np.sin(phi1),2))
    alpha0 = np.arctan(alpha0t/alpha0b)
    sigma01 = np.arctan2(np.tan(phi1),np.cos(alpha1))
    sigma02 = sigma01 + sigma12
    lambda01 = np.arctan(np.sin(alpha0)*np.sin(sigma01)/np.cos(sigma01))
    lambda0 = lambda1 - lambda01

    coords = np.empty((N,2))

    for i in range(N):
        sigma = sigma01 + i * ((distance/(N-1))/earthR)
        phiPt = np.cos(alpha0) * np.sin(sigma)
        phiPb = np.sqrt(np.power(np.cos(sigma),2) + np.power(np.sin(alpha0)*np.sin(sigma),2))
        phiP = np.arctan(phiPt/phiPb)
        lambdaP = np.arctan2(np.sin(alpha0) * np.sin(sigma) , np.cos(sigma)) + lambda0

        coords[i,0] = phiP
        coords[i,1] = lambdaP

    coords = coords * 180 / np.pi

    return coords

def plotFuelburn(coords, fuelArray, filepath):
    lats = coords[:,0]
    lons = coords[:,1]

    points = np.array([lons, lats]).T.reshape(-1, 1, 2)
    segments = np.concatenate([points[:-1], points[1:]], axis=1)

    fig = plt.figure(figsize=(10, 5))
    ax = plt.axes(projection=ccrs.PlateCarree())
    ax.set_global()
    ax.add_feature(cfeature.COASTLINE)
    #ax.add_feature(cfeature.BORDERS, linestyle=":")
    #ax.add_feature(cfeature.LAND, facecolor="lightgray")
    #ax.add_feature(cfeature.OCEAN, facecolor="lightblue")

    lc = LineCollection(
        segments,
        cmap="viridis",
        transform=ccrs.PlateCarree(),
        linewidth=3,
    )

    # Colour each segment by the average of its two endpoint values
    lc.set_array((fuelArray[:-1] + fuelArray[1:]) / 2)
    
    line = ax.add_collection(lc)
    cbar = plt.colorbar(line, ax=ax, orientation="vertical", pad=0.02, shrink=0.8)
    cbar.set_label(r'Fuel Burn ($kg/km^2$)')
    
    plt.title("Fuel Burn During Flight")
    plt.tight_layout()
    #plt.show()

    plt.savefig(filepath, dpi=300, bbox_inches="tight")
