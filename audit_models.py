"""Read selected public SLX metadata as ZIP/XML only. No model loading/evaluation."""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

def values(block):
    return {p.get("Name"):(p.text or "").strip() for p in block.iter("P") if p.get("Name")}

def pick(d, keys):
    return {k:d[k] for k in keys if k in d}

def audit(path):
    with zipfile.ZipFile(path) as z:
        root=ET.fromstring(z.read("simulink/systems/system_root.xml"))
        meta=ET.fromstring(z.read("metadata/coreProperties.xml"))
        version=next((el.text for el in meta.iter() if el.tag.split("}")[-1]=="version"),None)
        blocks=root.findall("Block")
        names={b.get("SID"):b.get("Name","").replace("\r"," ").replace("\n"," ") for b in blocks}
        def find_by_library(part):
            found=[b for b in blocks if part in values(b).get("SourceBlock","")]
            if len(found)!=1: raise ValueError(f"Expected one {part} block")
            return found[0]
        source=find_by_library("spsThreePhaseSourceLib")
        bridge=find_by_library("spsUniversalBridgeLib")
        pwm=find_by_library("spsPWMGenerator2LevelLib")
        transformer=find_by_library("spsThreePhaseTransformerTwoWindingsLib")
        line=find_by_library("spsDistributedParametersLineLib")
        powergui=find_by_library("sps_lib/powergui") if any("sps_lib/powergui" in values(b).get("SourceBlock","") for b in blocks) else find_by_library("spspowerguiLib")
        dc_caps=[b for b in blocks if values(b).get("BranchType")=="C" and "Capacitance" in values(b)]
        controllers=[dict(name=names[b.get("SID")],**pick(values(b),("P","I","SampleTime","UpperSaturationLimit","LowerSaturationLimit","AntiWindupMode"))) for b in blocks if "slpidlib/" in values(b).get("SourceBlock","")]
        harmonic_expressions={names[b.get("SID")]:values(b).get("Expr","") for b in blocks if b.get("Name","").startswith("Ih_")}
        edges=[]
        for node in root.findall("Line"):
            src=node.find("P[@Name='Src']")
            if src is None or not src.text: continue
            for dst in node.iter("P"):
                if dst.get("Name")=="Dst" and dst.text:
                    edges.append((src.text,dst.text))
        def edge(s,d):
            return any(a==s and b==d for a,b in edges)
        gate=edge(pwm.get("SID")+"#out:1",bridge.get("SID")+"#in:1")
        bridge_sid=bridge.get("SID")
        electron=any((a.startswith(bridge_sid+"#lconn:") or a.startswith(bridge_sid+"#rconn:") or b.startswith(bridge_sid+"#lconn:") or b.startswith(bridge_sid+"#rconn:")) for a,b in edges)
        scope_edges=[]
        for a,b in edges:
            target=names.get(b.split("#")[0],"")
            if target in ("Scope1","Scope4"):
                scope_edges.append({"source":names.get(a.split("#")[0],""),"source_port":a.split("#")[-1],"target":target})
        lut=[dict(name=names[b.get("SID")],**pick(values(b),("BreakpointsForDimension1","BreakpointsForDimension2","Table","ExtrapMethod","InterpMethod"))) for b in blocks if b.get("Name","").startswith("LUT_")]
        warnings=[]
        if harmonic_expressions: warnings.append("Harmonic injection uses prescribed sine expressions; no explicit electromechanical turbine model demonstrated.")
        if not gate and electron: warnings.append("Gate command disconnected while bridge electrical connections remain; validate passive conduction and baseline fairness.")
        if any(c.get("UpperSaturationLimit")=="inf" or c.get("LowerSaturationLimit")=="-inf" for c in controllers): warnings.append("At least one PI controller has unbounded output limits; use verified constraints before deployment.")
        return {"file":path.name,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"saved_release":version,"top_level_blocks":len(blocks),
            "source":pick(values(source),("Voltage","Frequency","SpecifyImpedance","ShortCircuitLevel","BaseVoltage","XRratio")),
            "transformer":pick(values(transformer),("NominalPower","Winding1","Winding2","UNITS")),
            "line":pick(values(line),("Length","Frequency","Resistance","Inductance","Capacitance")),
            "powergui":pick(values(powergui),("SimulationMode","SampleTime","frequency","frequencyindice","SolverType")),
            "pwm":pick(values(pwm),("Fc","Freq","Ts","ModulatingSignals")),
            "dc_capacitors":[pick(values(b),("Capacitance","InitialVoltage")) for b in dc_caps],
            "controllers":controllers,"harmonic_expressions":harmonic_expressions,
            "scope_edges":scope_edges,"lut":lut,"bridge_gate_connected":gate,"bridge_electrically_connected":electron,"warnings":warnings}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--models",type=Path,default=Path(__file__).parent)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    names=("model_stage1.slx","model_lut2.slx","model_noapf.slx")
    report={"evidence":"Static ZIP/XML metadata only; parameter values are not a dynamic validation.",
            "models":[audit(a.models/n) for n in names]}
    a.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("Audited three public SLX files without evaluating callbacks.")
if __name__=="__main__": main()

