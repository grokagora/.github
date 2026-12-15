"""Find dark, two-hour opportunities to measure motion without using any 2021–26 data."""

import argparse
import csv
import io
import sys
from pathlib import Path

import astropy.units as u
import numpy as np
from astropy.coordinates import AltAz, EarthLocation, SkyCoord, get_body, get_sun
from astropy.time import Time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'wide'))
from ephem import forecast, model


def site_location(code, sites):
    lon, rho, z = sites[code]
    angle = np.deg2rad(lon)
    xyz = np.array([rho * np.cos(angle), rho * np.sin(angle), z])
    return EarthLocation.from_geocentric(*xyz * 6378137, unit=u.m)


def opportunities(fit, code):
    start = int(Time('2026-12-16').mjd)
    # From December through January both sites have a single dark interval
    # within the first sixteen hours of each UTC day.
    mjd = start + np.arange(40)[:, None] + np.arange(97)[None, :] / 144
    times = Time(mjd.ravel(), format='mjd', scale='utc')
    location = site_location(code, fit[0].SITES)
    frame = AltAz(obstime=times, location=location)
    sun = get_sun(times).transform_to(frame).alt.deg.reshape(mjd.shape)
    moon = get_body('moon', times, location).transform_to(frame).alt.deg.reshape(mjd.shape)
    pos = model.predict(fit, [code] * times.size, times.mjd)
    coordinates = SkyCoord(pos[:, 0], pos[:, 1], unit='deg', frame='icrs')
    alt = coordinates.transform_to(frame).alt.deg.reshape(mjd.shape)
    coords = coordinates.reshape(mjd.shape)
    for day in range(len(mjd)):
        candidates = []
        for i in range(mjd.shape[1] - 12):
            sl = slice(i, i + 13)
            dark = sun[day, sl].max()
            lunar = moon[day, sl].max()
            lowest = alt[day, sl].min()
            shift = coords[day, i].separation(coords[day, i + 12]).arcsec
            if (dark <= -18 and lunar <= -5 and lowest >= 35 and shift >= 3):
                candidates.append((lowest, shift, i, dark, lunar))
        if candidates:
            altitude, motion, i, solar, lunar = max(candidates)
            yield (code, mjd[day, i], altitude, motion, solar, lunar)


def forecast_table():
    fit = forecast.solution()
    slots = [slot for site in ('W84', 'T09') for slot in opportunities(fit, site)]
    sites = [row[0] for row in slots for _ in range(3)]
    dates = [row[1] + hour / 24 for row in slots for hour in range(3)]
    positions, cov = model.predict(fit, sites, dates, True)
    stream = io.StringIO()
    table = csv.writer(stream, lineterminator='\n')
    table.writerow(('site utc ra_deg dec_deg minor_arcsec major_arcsec axis_east axis_north '
                    'motion_2h min_alt max_sun_alt max_moon_alt').split())
    for i, (xy, matrix) in enumerate(zip(positions, cov, strict=True)):
        code, start, altitude, motion, solar, lunar = slots[i // 3]
        values, axes = np.linalg.eigh(matrix)
        unit = axes[:, 1] * np.sign(axes[0, 1])
        table.writerow([code, Time(dates[i], format='mjd').isot[:16],
                        *(f'{v:.8f}' for v in xy),
                        *(f'{v:.5f}' for v in [*np.sqrt(values), *unit]),
                        *(f'{v:.2f}' for v in [motion, altitude, solar, lunar])])
    return stream.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    data = forecast_table()
    if parser.parse_args().check:
        if data != (HERE / 'forecast.csv').read_text():
            raise SystemExit('Window forecast changed')
    else:
        print(data, end='')
