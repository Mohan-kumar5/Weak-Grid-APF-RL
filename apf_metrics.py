"""Reference coherent-window harmonic analysis (research, not compliance)."""
from math import cos, sin, pi, hypot, sqrt, isfinite

def harmonic_thd(samples, fs, f0=50.0, max_harmonic=50):
    """Return THD percent and fundamental peak amplitude.

    Uniform samples must span an integral number of fundamental cycles.
    No windowing, grouping, frequency tracking or interharmonic assessment.
    """
    y = tuple(float(x) for x in samples)
    fs, f0 = float(fs), float(f0)
    if not all(isfinite(x) for x in (*y, fs, f0)):
        raise ValueError("Non-finite input")
    if fs <= 0 or f0 <= 0 or not isinstance(max_harmonic, int) or max_harmonic < 2:
        raise ValueError("Invalid sampling settings")
    n = len(y)
    cycles = n * f0 / fs
    if n < 4 or cycles < 1 or abs(cycles - round(cycles)) > 1e-9:
        raise ValueError("Require complete fundamental cycles")
    if max_harmonic*f0 >= fs/2:
        raise ValueError("Highest harmonic must be below Nyquist")
    def peak(h):
        angle = 2*pi*h*f0/fs
        return 2/n*hypot(sum(v*cos(angle*i) for i,v in enumerate(y)),
                         sum(v*sin(angle*i) for i,v in enumerate(y)))
    fund = peak(1)
    if fund <= max(1e-12, max(map(abs,y))*1e-10):
        raise ValueError("Fundamental too small")
    return 100*sqrt(sum(peak(h)**2 for h in range(2, max_harmonic+1)))/fund, fund

