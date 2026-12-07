import os
import json
import requests as re
from slugify import slugify

import jenkspy
import pandas as pd
import geopandas as gpd

import matplotlib.pyplot as plt
from shapely.ops import unary_union
from shapely import minimum_bounding_circle
from shapely import GeometryCollection, LineString, MultiPoint, Point, Polygon

def scale_quake_buffers(gdf, mag_col, factor, zoom):
    # 1. Project to Web Mercator (meters) to get perfect circles
    # gdf_m = gdf.to_crs(epsg=3857)
    
    # 2. Calculate meters per pixel at this zoom level (at the equator)
    # Formula: Circumference of Earth / (256 * 2^zoom)
    meters_per_pixel = 40075016.686 / (256 * (2 ** zoom))
    
    # 3. Apply the buffer
    # 'factor' here acts as your "pixel radius" per magnitude unit
    gdf['buffered_geometry'] = gdf.apply(
        lambda row: row.geometry.buffer(row[mag_col] * factor * meters_per_pixel), 
        axis=1
    )
    
    # 4. Project back to WGS84 for Datawrapper
    return gdf
    
def prepData(m, zoom):
    gdf = gpd.read_file(m['url'])

    gdf['longitude'] = gdf.geometry.x
    gdf['latitude'] = gdf.geometry.y
    
    gdf = gdf.to_crs('3857')

    gdf['time'] = pd.to_datetime(gdf['time'], unit='ms')
    gdf['date'] = gdf['time'].dt.floor('s')

    gdf['depth'] = gdf.geometry.z

    # scale_adjustment = 1 # subjective, based on each map
    # scaling_factor = 50 
    # gdf['size'] = gdf['mag'] ** scale_adjustment * scaling_factor

    zoom_diff = 13.12 - zoom
    multiplier = 2 ** zoom_diff
    meters_per_pixel_ref = 38
    gdf['size'] = gdf['mag'] * 2 * meters_per_pixel_ref * multiplier
    
    gdf['buffered_geometry'] = gdf.geometry.buffer(gdf['size'])

    # gdf = scale_quake_buffers(gdf, 'mag', 5, 13.12)
    
    gdf['opacity'] = pd.qcut(
        gdf['time'],
        q=10, # Number of quantiles (quartiles)
        labels=[0.55,0.6,0.65,0.7,0.75,0.8,0.85,0.9,0.95,1]
    )
    
    gdf['opacity'] = gdf['opacity'].astype(float).round(2)
    
    gdf_trim = gdf[['place','date','time','title','detail', 'mag', 'felt', 'cdi', 'mmi', 'depth', 'opacity','latitude','longitude','buffered_geometry']]\
        .rename(columns={'buffered_geometry':'geometry'})
    
    gdf_trim = gdf_trim.to_crs('4326')
    
    gdf_trim['name'] = (gdf_trim['opacity']*100).round(0).astype(int).astype(str) + '%'
    
    return gdf_trim

# Datawrapper API token lives in .env (gitignored). `pipenv run` / `pipenv shell` load it automatically.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass
DATAWRAPPER_TOKEN = os.environ.get('DATAWRAPPER_TOKEN')
if not DATAWRAPPER_TOKEN:
    print('eq_functions: DATAWRAPPER_TOKEN not set; add it to .env to update Datawrapper charts')
datawrapper_api_url = "https://api.datawrapper.de/v3/charts"

headers = {
    "authorization": f"Bearer { DATAWRAPPER_TOKEN }",
    "Accept": "*/*",
    "Content-Type": "application/json"
}

# this barely works
def getMapBounds(gdf):
    # Calculate centroid and boundaries for Datawrapper (top, right, left, bottom)
    
    # Centroid
    merged_geometry = gdf.unary_union
    centroid = merged_geometry.centroid
    # Return as list
    datawrapper_centroid_coords = [centroid.x, centroid.y]

    # Get the bounding box of the GeoDataFrame
    minx, miny, maxx, maxy = gdf.total_bounds
    
    # Calculate the midpoints for X and Y axes
    mid_x = (minx + maxx) / 2
    mid_y = (miny + maxy) / 2
    
    # Create the center points for each side
    top_point    = [mid_x, maxy]
    bottom_point = [mid_x, miny]
    left_point   = [minx,  mid_y]
    right_point  = [maxx,  mid_y]

    datawrapper_fit_coords = {
        "top": top_point,
        "right": right_point,
        "bottom": bottom_point,
        "left": left_point
    }    
    
    return datawrapper_centroid_coords, datawrapper_fit_coords

def get_markers(map):
    markers = [
        {
            "id": "g-earthquake-scaled-circles",
            "type": "group",
            "title": "Scaled circles",
            "visible": True,
            "locked": True,
            "_index": 5
        }   
    ]
    for idx,feature in enumerate(map['features']):
        marker = {
            'id': f'{slugify(feature["properties"]["title"])}',
            'type': 'area',
            'visible': True,
            'exactShape': True,
            'properties': {
                'fill': '#b75a36',
                # 'fill-opacity': feature['properties']['opacity'],
                'fill-opacity': 0,
                'stroke': '#b75a36',
                'stroke-opacity': feature['properties']['opacity'],
            },
            'title': feature['properties']['title'],
            'groupId': 'g-earthquake-scaled-circles'
        }
        del feature['id'] 
        feature['properties'] = []
        marker['feature'] = feature
        markers.append(marker)

    return markers

def updateChart(gdf, m):

    place = m['place']
    chartId = m['chartId']
    source_url = m['source_url']
    
    centroid, fit = getMapBounds(gdf)

    print(centroid, fit)

    map_geojson = json.loads(gdf.drop(['date','time'], axis=1).to_json())
    
    chart = re.put(
        f'{datawrapper_api_url}/{chartId}/data',
        headers=headers,
        data=json.dumps({ "markers": get_markers(map_geojson) })
    )

    update_chart = re.patch(
        f'{datawrapper_api_url}/{chartId}',
        headers=headers,
        data=json.dumps(
            {
                "title": f"Earthquake clusters in {place}",
                "lastEditStep": 3,
                "metadata": {
                    "describe": {
                      "source-name": "U.S. Geological Survey",
                      "source-url": source_url
                    },
                    "visualize": {
                        "view": {
                          "fit": fit,
                          "center": centroid
                        },
                        "scale": True,
                        "scaleUnit": "imperial"
                    }
                }
            }
        )
    )
    return update_chart.status_code

# ── USGS Quaternary fault database ────────────────────────────────────────────
# Uses the copy in ../geodata if it's there; otherwise downloads the current
# release from USGS into input/ (gitignored) the first time it's needed.
from pathlib import Path
import zipfile
import urllib.request

PROJECT_DIR = Path(__file__).resolve().parent
QFAULTS_URL = 'https://earthquake.usgs.gov/static/lfs/nshm/qfaults/Qfaults_GIS.zip'
QFAULTS_GEODATA = PROJECT_DIR.parent / 'geodata' / 'faults' / 'data' / 'Qfaults_GIS.zip'
QFAULTS_LOCAL = PROJECT_DIR / 'input' / 'Qfaults_GIS.zip'


def qfaults_zip():
    """Path to the Quaternary fault database zip, downloading it if needed."""
    if QFAULTS_GEODATA.exists():
        return QFAULTS_GEODATA
    if not QFAULTS_LOCAL.exists():
        print(f'Downloading {QFAULTS_URL} ...')
        QFAULTS_LOCAL.parent.mkdir(exist_ok=True)
        urllib.request.urlretrieve(QFAULTS_URL, QFAULTS_LOCAL)
    return QFAULTS_LOCAL


def read_qfaults(layer='Qfaults_US_Database'):
    """Read a shapefile from the USGS fault database zip by name.

    'Qfaults_US_Database' is every onshore fault; 'ca_offshore' is California
    offshore faults. Finds the file wherever it sits inside the zip, since USGS
    has rearranged the zip between releases.
    """
    z = qfaults_zip()
    with zipfile.ZipFile(z) as zf:
        matches = [n for n in zf.namelist() if Path(n).name.lower() == f'{layer.lower()}.shp']
        shps = sorted(Path(n).stem for n in zf.namelist() if n.lower().endswith('.shp'))
    if not matches:
        raise ValueError(f'{layer}.shp not found in {z.name}. Shapefiles in it: {shps}')
    return gpd.read_file(f'zip://{z}!{matches[0]}')
