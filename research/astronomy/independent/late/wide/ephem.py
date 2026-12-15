"""Generate C024 search tracks using the frozen 16-input fit."""

import importlib.util
from pathlib import Path

import numpy as np
from astropy.time import Time

ROOT = Path(__file__).resolve().parent
RAW = ROOT / ".raw"
spec = importlib.util.spec_from_file_location("forecast", ROOT.parents[1] / "nights/forecast.py")
forecast = importlib.util.module_from_spec(spec)
spec.loader.exec_module(forecast)
model = forecast.load("trajectory.py")


def elements(solution):
    orbit, _, state = solution
    angle = np.radians(23.4392911)
    co, si = np.cos(angle), np.sin(angle)
    r, v = state.x.reshape(2, 3) @ np.array([[1, 0, 0], [0, co, -si], [0, si, co]])
    h = np.cross(r, v)
    normal = h / np.linalg.norm(h)
    node = np.cross([0, 0, 1], normal)
    node /= np.linalg.norm(node)
    evec = np.cross(v, h) / orbit.MU - r / np.linalg.norm(r)
    e = np.linalg.norm(evec)
    a = 1 / (2 / np.linalg.norm(r) - v @ v / orbit.MU)
    E = np.arctan2(r @ v / np.sqrt(orbit.MU * a), 1 - np.linalg.norm(r) / a)
    epoch = round(orbit.EPOCH)
    mean = E - e * np.sin(E) + (epoch - orbit.EPOCH) * np.sqrt(orbit.MU / a**3)
    peri = np.arctan2(evec @ np.cross(normal, node), evec @ node)
    return dict(epoch=Time(epoch, format="mjd").isot[:10], a=round(a, 6), e=round(e, 7),
                i=round(np.degrees(np.arccos(normal[2])), 5),
                longi=round(np.degrees(np.arctan2(node[1], node[0])) % 360, 5),
                peri=round(np.degrees(peri) % 360, 5), anom=round(np.degrees(mean) % 360, 5))


def geocentric(solution, times):
    solution[0].SITES["500"] = (0, 0, 0)
    return model.predict(solution, ["500"] * len(times), times)
