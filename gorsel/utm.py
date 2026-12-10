"""UTM 37N (WGS84) <-> enlem/boylam donusumu. Ag netOffset=0 oldugu icin SUMO x,y = UTM."""
import math

A = 6378137.0
F = 1 / 298.257223563
K0 = 0.9996
ZONE = 37
E2 = F * (2 - F)
EP2 = E2 / (1 - E2)
LON0 = math.radians((ZONE - 1) * 6 - 180 + 3)


def xy_to_lonlat(x, y):
    x -= 500000.0
    m = y / K0
    mu = m / (A * (1 - E2 / 4 - 3 * E2**2 / 64 - 5 * E2**3 / 256))
    e1 = (1 - math.sqrt(1 - E2)) / (1 + math.sqrt(1 - E2))
    p = (mu + (3 * e1 / 2 - 27 * e1**3 / 32) * math.sin(2 * mu)
         + (21 * e1**2 / 16 - 55 * e1**4 / 32) * math.sin(4 * mu)
         + (151 * e1**3 / 96) * math.sin(6 * mu) + (1097 * e1**4 / 512) * math.sin(8 * mu))
    c1 = EP2 * math.cos(p) ** 2
    t1 = math.tan(p) ** 2
    n1 = A / math.sqrt(1 - E2 * math.sin(p) ** 2)
    r1 = A * (1 - E2) / (1 - E2 * math.sin(p) ** 2) ** 1.5
    d = x / (n1 * K0)
    lat = p - (n1 * math.tan(p) / r1) * (d**2 / 2 - (5 + 3 * t1 + 10 * c1 - 4 * c1**2 - 9 * EP2) * d**4 / 24
                                         + (61 + 90 * t1 + 298 * c1 + 45 * t1**2 - 252 * EP2 - 3 * c1**2) * d**6 / 720)
    lon = LON0 + (d - (1 + 2 * t1 + c1) * d**3 / 6
                  + (5 - 2 * c1 + 28 * t1 - 3 * c1**2 + 8 * EP2 + 24 * t1**2) * d**5 / 120) / math.cos(p)
    return math.degrees(lon), math.degrees(lat)


def lonlat_to_xy(lon, lat):
    la, lo = math.radians(lat), math.radians(lon)
    n = A / math.sqrt(1 - E2 * math.sin(la) ** 2)
    t = math.tan(la) ** 2
    c = EP2 * math.cos(la) ** 2
    a = math.cos(la) * (lo - LON0)
    m = A * ((1 - E2 / 4 - 3 * E2**2 / 64 - 5 * E2**3 / 256) * la
             - (3 * E2 / 8 + 3 * E2**2 / 32 + 45 * E2**3 / 1024) * math.sin(2 * la)
             + (15 * E2**2 / 256 + 45 * E2**3 / 1024) * math.sin(4 * la)
             - (35 * E2**3 / 3072) * math.sin(6 * la))
    x = K0 * n * (a + (1 - t + c) * a**3 / 6 + (5 - 18 * t + t**2 + 72 * c - 58 * EP2) * a**5 / 120) + 500000.0
    y = K0 * (m + n * math.tan(la) * (a**2 / 2 + (5 - t + 9 * c - 4 * c**2) * a**4 / 24
                                      + (61 - 58 * t + t**2 + 600 * c - 330 * EP2) * a**6 / 720))
    return x, y
