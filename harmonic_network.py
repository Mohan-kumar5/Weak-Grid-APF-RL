"""Balanced harmonic phasor screening model; deliberately not an EMT or RL solver.

All phasors are per-phase RMS. Fundamental voltage is assumed stiff at nominal
PCC voltage for normalization. Grid impedance is an R-L Thevenin equivalent
referred to the PCC. No capacitance, resonance, converter dynamics, thermal limits
or feedback are represented, so results are NOT safe controller settings.
"""
from dataclasses import dataclass
from math import pi, sqrt, isfinite, hypot
from typing import Mapping

@dataclass(frozen=True)
class Grid:
    vll_rms: float
    base_va: float
    scr: float
    xr: float
    frequency: float
    def __post_init__(self):
        vals=(self.vll_rms,self.base_va,self.scr,self.xr,self.frequency)
        if not all(isfinite(v) and v>0 for v in vals):
            raise ValueError("All grid values must be finite and positive")
    @property
    def z1(self):
        return self.vll_rms**2/(self.scr*self.base_va)
    @property
    def r(self):
        return self.z1/hypot(1,self.xr)
    @property
    def x1(self):
        return self.r*self.xr
    @property
    def inductance_h(self):
        return self.x1/(2*pi*self.frequency)
    @property
    def vphase_rms(self):
        return self.vll_rms/sqrt(3)
    def impedance(self,h):
        if not isinstance(h,int) or h<1:
            raise ValueError("Harmonic order must be a positive integer")
        return complex(self.r,h*self.x1)

def validate_spectrum(currents: Mapping[int,complex]):
    data=dict(currents)
    if not data:
        raise ValueError("Supply at least one harmonic")
    for h,i in data.items():
        if not isinstance(h,int) or h<2 or h%3==0:
            raise ValueError("Only non-triplen harmonics in balanced three-wire case")
        if not all(isfinite(v) for v in (complex(i).real,complex(i).imag)):
            raise ValueError("Invalid current phasor")
    return data

def current_rms(spectrum):
    return sqrt(sum(abs(i)**2 for i in spectrum.values()))

def voltage_thd(grid,currents,compensation=None):
    """Voltage THD in percent relative to assumed nominal fundamental RMS.
    Grid harmonic voltage = Z_h*(I_load,h - I_comp,h), neglecting background.
    """
    currents=validate_spectrum(currents); comp={} if compensation is None else dict(compensation)
    if set(comp)-set(currents):
        raise ValueError("Compensation contains unknown harmonic")
    if not all(isfinite(complex(i).real) and isfinite(complex(i).imag) for i in comp.values()):
        raise ValueError("Invalid compensation")
    return 100*sqrt(sum(abs(grid.impedance(h)*(i-comp.get(h,0)))**2 for h,i in currents.items()))/grid.vphase_rms

def proportional(currents,budget):
    """Equal cancellation fraction, harmonic RMS-current constraint."""
    currents=validate_spectrum(currents)
    if not isfinite(budget) or budget<0:
        raise ValueError("Current budget must be finite and nonnegative")
    total=current_rms(currents)
    scale=min(1,budget/total) if total else 0
    return {h:i*scale for h,i in currents.items()}

def weighted_allocation(grid,currents,budget):
    """Optimal in this simplified separable model only.

    Minimize sum |Z_h|^2 |I_h-C_h|^2 subject to sum |C_h|^2 <= budget^2.
    C_h = w_h/(w_h+lambda)*I_h, with w_h = |Z_h|^2 and lambda >= 0.
    The monotone budget condition is solved by bracketed bisection.
    This is a static mathematical lower bound, not a controller or RL agent.
    """
    currents=validate_spectrum(currents)
    if not isfinite(budget) or budget<0:
        raise ValueError("Current budget must be finite and nonnegative")
    total=current_rms(currents)
    if budget==0:
        return {h:0j for h in currents}
    if budget>=total:
        return {h:complex(i) for h,i in currents.items()}
    weights={h:abs(grid.impedance(h))**2 for h in currents}
    # Dimensionless multiplier improves conditioning across voltage bases.
    weight_scale=max(weights.values())
    weights={h:w/weight_scale for h,w in weights.items()}
    def plan(lam):
        return {h:i*weights[h]/(weights[h]+lam) for h,i in currents.items()}
    lo,hi=0.,1.
    while current_rms(plan(hi))>budget:
        hi*=2
        if not isfinite(hi): raise ValueError("Unable to bracket budget")
    for _ in range(80):
        mid=(lo+hi)/2
        if current_rms(plan(mid))>budget: lo=mid
        else: hi=mid
    return plan(hi)

