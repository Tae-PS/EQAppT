from pathlib import Path

def replace_once(path: str, old: str, new: str, label: str) -> None:
    file = Path(path)
    if not file.is_file():
        raise SystemExit(f"{label}: missing file {path}")
    source = file.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor in {path}, found {count}")
    file.write_text(source.replace(old, new, 1), encoding="utf-8")

# 1) Make the 10-band option use the same full audible range as every other layout.
replace_once(
    "Models/Preset.swift",
    "static let frequencies: [Float] = [31.25, 62.5, 125, 250, 500, 1_000, 2_000, 4_000, 8_000, 16_000]",
    "static let frequencies: [Float] = (0..<10).map { 25 * pow(20_000 / 25, Float($0) / 9) }",
    "Graphic EQ frequency range"
)

# 2) Make editing actions participate in the existing undo history.
replace_once(
    "Audio/Nodes/GraphicEQNode.swift",
    """        guard (0..<bandCount).contains(band) else { return }
        let value = min(12, max(-12, db))
        if bank == .a { gainsA[band] = value } else { gainsB[band] = value }""",
    """        guard (0..<bandCount).contains(band) else { return }
        let value = min(12, max(-12, db))
        guard (bank == .a ? gainsA[band] : gainsB[band]) != value else { return }
        recordUndo()
        if bank == .a { gainsA[band] = value } else { gainsB[band] = value }""",
    "Graphic EQ gain undo"
)
replace_once(
    "Audio/Nodes/GraphicEQNode.swift",
    """        preampDB = min(12, max(-24, db))
        preampUnit.globalGain = preampDB""",
    """        let value = min(12, max(-24, db))
        guard preampDB != value else { return }
        recordUndo()
        preampDB = value
        activePresetName = nil
        preampUnit.globalGain = preampDB""",
    "Graphic EQ preamp undo"
)
replace_once(
    "Audio/Nodes/GraphicEQNode.swift",
    """        let b = bank ?? selectedBank
        if b == .a { mutedA[index] = muted } else { mutedB[index] = muted }""",
    """        let b = bank ?? selectedBank
        guard (b == .a ? mutedA[index] : mutedB[index]) != muted else { return }
        recordUndo()
        if b == .a { mutedA[index] = muted } else { mutedB[index] = muted }""",
    "Graphic EQ mute undo"
)
replace_once(
    "Audio/Nodes/GraphicEQNode.swift",
    """    func resetFlat() {
        if selectedBank == .a""",
    """    func resetFlat() {
        recordUndo()
        if selectedBank == .a""",
    "Graphic EQ reset undo"
)

# 3) Ensure Console uses the live band count/frequency array and has a visible selector.
console_path = Path("UI/Common/DSPConsoleView.swift")
if not console_path.is_file():
    raise SystemExit("DSP Console source is missing")
cs = console_path.read_text(encoding="utf-8")

old_title = 'sectionTitle("GRAPHIC EQ · 10 BAND", subtitle: "31 Hz – 16 kHz · ±12 dB")'
new_title = 'sectionTitle("GRAPHIC EQ · \\(eq.bandCount) BAND", subtitle: "25 Hz – 20 kHz · ±12 dB")'
if old_title in cs:
    cs = cs.replace(old_title, new_title, 1)
elif new_title not in cs:
    raise SystemExit("DSP Console: Graphic EQ title anchor not found")

old_freq_loop = 'ForEach(GraphicEQSpec.frequencies.indices, id: \\.self)'
new_freq_loop = 'ForEach(eq.frequencies.indices, id: \\.self)'
if old_freq_loop in cs:
    cs = cs.replace(old_freq_loop, new_freq_loop, 1)
elif new_freq_loop not in cs:
    raise SystemExit("DSP Console: frequency loop anchor not found")

old_freq_label = 'GraphicEQSpec.label(for: GraphicEQSpec.frequencies[index])'
new_freq_label = 'GraphicEQNode.label(for: eq.frequencies[index])'
if old_freq_label in cs:
    cs = cs.replace(old_freq_label, new_freq_label, 1)
elif new_freq_label not in cs:
    raise SystemExit("DSP Console: frequency label anchor not found")

selector_anchor = new_title
selector = r'''
            HStack(spacing: 8) {
                Button("EQ A") { eq.selectBank(.a) }
                    .buttonStyle(.borderedProminent)
                    .tint(eq.selectedBank == .a ? .cyan : .gray)
                Button("EQ B") { eq.selectBank(.b) }
                    .buttonStyle(.borderedProminent)
                    .tint(eq.selectedBank == .b ? .cyan : .gray)
                Menu {
                    ForEach([5, 7, 10, 15, 30, 35, 45, 60], id: \.self) { count in
                        Button("\(count) Bands") { eq.setBandCount(count) }
                    }
                } label: {
                    Label("\(eq.bandCount) BAND", systemImage: "slider.horizontal.3")
                }
                .buttonStyle(.bordered)
            }
'''
if "เลือกจำนวนแบนด์" not in cs and "Label(\"\\(eq.bandCount) BAND\"" not in cs:
    if selector_anchor not in cs:
        raise SystemExit("DSP Console: cannot insert band selector")
    cs = cs.replace(selector_anchor, selector_anchor + selector, 1)

console_path.write_text(cs, encoding="utf-8")

# 4) Keep the project version metadata aligned with the next source update.
project_path = Path("project.yml")
if not project_path.is_file():
    raise SystemExit("project.yml is missing")
project = project_path.read_text(encoding="utf-8")
project = project.replace('CFBundleShortVersionString: "2.3"', 'CFBundleShortVersionString: "2.4"')
project = project.replace('CFBundleVersion: "23"', 'CFBundleVersion: "24"')
if 'CFBundleShortVersionString: "2.4"' not in project or 'CFBundleVersion: "24"' not in project:
    raise SystemExit("Could not set EQApp version 2.4 / build 24")
project_path.write_text(project, encoding="utf-8")

print("EQApp v2.4 source preparation patch applied")
