"""Fit the same two-event model to each available field and band separately."""

import csv
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from model import observations, fit

GROUPS = {
    233159149: (826214200011386, 849204300008141, 826114200001813,
                849104300005262, 826314200004773, 849304300009865),
    236763654: (848205400006414, 849208300005554, 849108300003336, 848305400017501),
}

if __name__ == "__main__":
    report = csv.writer(sys.stdout, lineterminator="\n")
    report.writerow("tic oid band count period_day epoch_hmjd phase primary_mag secondary_mag shift_min".split())
    sample = {oid: (t, d) for oid, t, d in observations()}
    for tic, codes in GROUPS.items():
        for oid in codes:
            t, d = sample[oid]
            band = "gri"[int(str(oid)[3]) - 1]
            p, epoch, phase, first, second = fit(codes[0], t, d)[:5]
            report.writerow([tic, oid, band, len(t), f"{p:.8f}", f"{epoch:.6f}", f"{phase:.6f}",
                             f"{first:.4f}", f"{second:.4f}", f"{(phase - .5) * p * 1440:.2f}"])
