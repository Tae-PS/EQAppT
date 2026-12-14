from pathlib import Path
import re

project = Path("project.yml")
if not project.is_file():
    raise SystemExit("project.yml not found after extracting EQApp source")
text = project.read_text(encoding="utf-8")

def set_yaml_scalar(source, key, value):
    pattern = re.compile(rf"(?m)^(\s*{re.escape(key)}:\s*)[^\n#]+")
    updated, count = pattern.subn(rf"\g<1>{value}", source, count=1)
    if count != 1:
        raise SystemExit(f"Could not uniquely update {key} in project.yml")
    return updated

text = set_yaml_scalar(text, "CFBundleShortVersionString", '"3.1"')
text = set_yaml_scalar(text, "CFBundleVersion", '"31"')
project.write_text(text, encoding="utf-8")

# Fail early if the preserved 3.0 DSP toolkit was not copied into the build source.
required = [
    Path("Audio/AdvancedDSPToolkit.swift"),
    Path("Audio/AdvancedDSPAnalysis.swift"),
    Path("Tests/AdvancedDSPToolkitTests.swift"),
    Path("Tests/AdvancedDSPAnalysisTests.swift"),
    Path("Audio/Nodes/ChannelMatrixNode.swift"),
    Path("Audio/DSP/ChannelMatrixCore.swift"),
]
missing = [str(path) for path in required if not path.is_file()]
if missing:
    raise SystemExit("EQApp 3.1 required modules missing: " + ", ".join(missing))

print("EQApp 3.1 metadata set to 3.1 (31); preserved DSP and Channel Matrix modules verified")
