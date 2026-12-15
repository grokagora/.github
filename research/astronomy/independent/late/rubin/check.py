"""Verify the frozen path and the absence of even field alerts in this snapshot."""

import argparse
import csv
import json

from fetch import CACHE, HERE, fetch
from forecast import fields


def check(live):
    if fields() != (HERE / 'fields.csv').read_text():
        raise ValueError('Forecast changed')
    with (HERE / 'fields.csv').open() as stream:
        cones = list(csv.DictReader(stream))
    if len(cones) != 41:
        raise ValueError('Incomplete path')
    for row in cones:
        summaries = json.loads((CACHE / (row['start_mjd'] + '.json')).read_bytes())
        if summaries != []:
            raise ValueError('New alerts require a fresh exact position and motion test')
    if live:
        control = dict(start_mjd='example', ra='8.986275', dec='-42.709834', radius_arcsec=5)
        fetch(control)
        if not json.loads((CACHE / 'example.json').read_bytes()):
            raise ValueError('Missing broker control')
    print('41 empty cones. No motion comparison possible.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--control', action='store_true')
    check(parser.parse_args().control)
