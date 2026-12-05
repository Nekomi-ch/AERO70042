import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs

def plot_sfc_cs(grid_data,plot_data,filepath, label: str = 'Data'):
    # grid_data should be an xarray dataset, and can be created by running
    # grid_data = xr.open_dataset('GC_Output/c48_grid.nc')
    # plot_data must have dimensions [6, N, N] where N is the resolution of
    # the cubed-sphere grid (usually 48, a.k.a. a C48 grid)
    # label is optional
    cs_lons = grid_data['lon'].values
    cs_lats = grid_data['lat'].values

    # Generate a set of axes using a geographical projection
    f, ax = plt.subplots(1,1,figsize=(8,8),subplot_kw={'projection': ccrs.PlateCarree()})

    # Prepare to store the result of plotting each of the six faces
    im_vec = []
    clim = [np.inf,-np.inf]

    # Iterate over the six faces
    for i_f in range(6):
        # Plot just the data on this face, using this face's lat/lon data
        im = ax.pcolormesh(cs_lons[i_f,...],cs_lats[i_f,...],plot_data[i_f,...])
        im_vec.append(im)
        # If necessary, expand the color bar limits based on what was on this face
        im_clim = im.get_clim()
        clim[0] = min(clim[0],im_clim[0])
        clim[1] = max(clim[1],im_clim[1])

    # Make the color limits symmetrical
    clim = np.array([-1,1]) * np.max(np.abs(clim))

    # Update the color limits (and colormap) on each of the six faces
    for im in im_vec:
        im.set_cmap('RdBu_r')
        im.set_clim(clim)

    cb = plt.colorbar(im,ax=ax,orientation='horizontal')
    cb.set_label(label)
    ax.coastlines()

    plt.savefig(filepath, dpi=300, bbox_inches="tight")

    return f, ax, im_vec, cb


