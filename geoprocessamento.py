from math import radians, cos, sin, asin, sqrt
from typing import List, Dict

def haversine_distance_km(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance between two points 
    on the earth (specified in decimal degrees). Returns kilometers.
    """
    # convert decimal degrees to radians 
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    # haversine formula 
    dlat = lat2 - lat1 
    dlon = lon2 - lon1 
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a)) 
    km = 6367 * c
    return km

def nearby_points(origin, points:list, radius_km:float):
    """
    origin: [lat, lon]
    points: list of documents with 'coordenadas': {'latitude':..., 'longitude':...}
    returns list of points within radius_km of origin
    """
    lat0, lon0 = origin[0], origin[1]
    res = []
    for p in points:
        try:
            lat = float(p["coordenadas"]["latitude"]); lon = float(p["coordenadas"]["longitude"])
            d = haversine_distance_km(lat0, lon0, lat, lon)
            if d <= radius_km:
                res.append(p)
        except Exception:
            continue
    return res
