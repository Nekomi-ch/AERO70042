import sys
import xarray as xr 
import matplotlib.pyplot as plt
import matplotlib
import numpy as np
import cartopy.crs as ccrs
import cartopy.feature as cfeature


# Getting input path
inputPath = sys.argv[1]

#NC FILES
ds = xr.open_dataset(inputPath + "Emissions/ATLANTIC.nc")
print(ds)
nox = ds["nox"]
print(nox)

nox = nox.sel(time="2019-01-01")

# Coordinate names
lat_name = "lat"
lon_name = "lon"
lev_name = "lev"

# Sum the data over all altitude levels.
# This removes the lev dimension while retaining latitude and longitude.
if lev_name in nox.dims:
    nox = nox.sum(dim=lev_name, skipna=True)

# Select the first value of any remaining non-spatial dimensions, such as time.
extra_dims = [
    dim for dim in nox.dims
    if dim not in (lat_name, lon_name)
]
if extra_dims:
    nox = nox.isel({dim: 0 for dim in extra_dims})

# Ensure the data are ordered as latitude, longitude.
nox = nox.transpose(lat_name, lon_name)

# Ensure the data are ordered as latitude, longitude.
nox = nox.transpose(lat_name, lon_name)


fig = plt.figure(figsize=(12, 6))
ax = plt.axes(projection=ccrs.PlateCarree())

# Plot gridded data; lon/lat are used as geographic coordinates
mesh = nox.plot.pcolormesh(
    ax=ax,
    transform=ccrs.PlateCarree(),
    x="lon",
    y="lat",
    shading="auto",
    cmap="viridis",
    add_colorbar=True,
    cbar_kwargs={"label": nox.name},
)

ax.set_global()
ax.coastlines(linewidth=0.8)
ax.add_feature(cfeature.BORDERS, linewidth=0.3)
ax.gridlines(draw_labels=True, linewidth=0.4, alpha=0.5)
ax.set_title(f"NOx on a global map")

plt.tight_layout()
#plt.show()

plt.savefig("global_map.png", dpi=300, bbox_inches="tight")

ds.close()


#NPZ FILES
#data = np.load(inputPath + "GC_Output/atlantic_data_v2.npz")
#lst = data.files
#for item in lst:
#    print(item)
#    print(data[item])
