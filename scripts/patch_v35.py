from pathlib import Path

def source_file(relative):
    path = Path(relative)
    if path.is_file():
        return path
    matches = list(Path(".").rglob(path.name))
    if len(matches) != 1:
        raise SystemExit(f"Expected exactly one {relative}; found {len(matches)}")
    return matches[0]

def replace_once(text, old, new, label):
    count = text.count(old)
    if count == 0 and new in text:
        return text
    if count != 1:
        raise SystemExit(f"{label}: expected one source anchor, found {count}")
    return text.replace(old, new, 1)

# Parametric EQ: add precise, repeatable +/- controls beside the existing continuous sliders.
param_path = source_file("UI/EQ/ParametricEQView.swift")
param = param_path.read_text(encoding="utf-8")

freq_anchor = """            }

            // Gain
            labeledRow("Gain", String(format: "%+.1f dB", band.gainDB)) {"""
freq_add = """            }
            HStack(spacing: 8) {
                stepButton("minus") {
                    eq.editBand(band.id) { $0.frequency = max(BandConfig.frequencyRange.lowerBound, $0.frequency / Float(pow(2.0, 1.0 / 12.0))) }
                }
                Text("±1 semitone").font(.caption2).foregroundStyle(.secondary)
                Spacer()
                stepButton("plus") {
                    eq.editBand(band.id) { $0.frequency = min(BandConfig.frequencyRange.upperBound, $0.frequency * Float(pow(2.0, 1.0 / 12.0))) }
                }
            }

            // Gain
            labeledRow("Gain", String(format: "%+.1f dB", band.gainDB)) {"""
param = replace_once(param, freq_anchor, freq_add, "Frequency fine controls")

gain_anchor = """            .opacity(band.type.usesGain ? 1 : 0.4)

            // Q (log)"""
gain_add = """            .opacity(band.type.usesGain ? 1 : 0.4)
            HStack(spacing: 8) {
                stepButton("minus") { eq.editBand(band.id) { $0.gainDB = max(BandConfig.gainRange.lowerBound, $0.gainDB - 0.1) } }
                Text("0.1 dB").font(.caption2).foregroundStyle(.secondary)
                Spacer()
                stepButton("plus") { eq.editBand(band.id) { $0.gainDB = min(BandConfig.gainRange.upperBound, $0.gainDB + 0.1) } }
            }
            .disabled(!band.type.usesGain)

            // Q (log)"""
param = replace_once(param, gain_anchor, gain_add, "Gain fine controls")

q_anchor = """            .opacity(band.type.usesSlope && band.slope != .db12 ? 0.4 : 1)

            if band.type.usesSlope {"""
q_add = """            .opacity(band.type.usesSlope && band.slope != .db12 ? 0.4 : 1)
            HStack(spacing: 8) {
                stepButton("minus") { eq.editBand(band.id) { $0.q = max(BandConfig.qRange.lowerBound, $0.q - 0.05) } }
                Text("0.05 Q").font(.caption2).foregroundStyle(.secondary)
                Spacer()
                stepButton("plus") { eq.editBand(band.id) { $0.q = min(BandConfig.qRange.upperBound, $0.q + 0.05) } }
            }
            .disabled(band.type.usesSlope && band.slope != .db12)

            if band.type.usesSlope {"""
param = replace_once(param, q_anchor, q_add, "Q fine controls")

helper_anchor = """    private func editing(_ isEditing: Bool) {
        if isEditing { eq.beginEdit() } else { eq.endEdit() }
    }"""
helper_add = """    private func stepButton(_ symbol: String, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Image(systemName: symbol)
                .font(.system(size: 12, weight: .bold))
                .frame(width: 34, height: 30)
                .background(Color.secondary.opacity(0.18), in: RoundedRectangle(cornerRadius: 7))
        }
        .buttonStyle(.plain)
        .accessibilityLabel(symbol == "plus" ? "เพิ่มค่าทีละขั้น" : "ลดค่าทีละขั้น")
    }

    private func editing(_ isEditing: Bool) {
        if isEditing { eq.beginEdit() } else { eq.endEdit() }
    }"""
param = replace_once(param, helper_anchor, helper_add, "Fine-control button helper")
param_path.write_text(param, encoding="utf-8")

# DSP Console: fit every section button on screen; avoid a horizontally scrolling tab strip.
console_path = source_file("UI/Common/DSPConsoleView.swift")
console = console_path.read_text(encoding="utf-8")
old_picker = """    private var sectionPicker: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                ForEach(sections, id: \\.self) { item in
                    Button { selectedSection = item } label: {
                        Text(item).font(.system(size: 12, weight: .heavy, design: .rounded))
                            .foregroundStyle(selectedSection == item ? .black : .cyan)
                            .padding(.horizontal, 15).padding(.vertical, 11)
                            .background(selectedSection == item ? Color.cyan : Color.white.opacity(0.07), in: RoundedRectangle(cornerRadius: 10))
                            .overlay(RoundedRectangle(cornerRadius: 10).stroke(Color.cyan.opacity(0.35), lineWidth: 1))
                    }.buttonStyle(.plain)
                }
            }
        }
    }"""
new_picker = """    private var sectionPicker: some View {
        LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 7), count: 4), spacing: 7) {
            ForEach(sections, id: \\.self) { item in
                Button { selectedSection = item } label: {
                    VStack(spacing: 4) {
                        Image(systemName: sectionIcon(item))
                            .font(.system(size: 15, weight: .semibold))
                        Text(item).font(.system(size: 10, weight: .heavy, design: .rounded))
                    }
                    .foregroundStyle(selectedSection == item ? .black : .cyan)
                    .frame(maxWidth: .infinity, minHeight: 43)
                    .background(selectedSection == item ? Color.cyan : Color.white.opacity(0.07), in: RoundedRectangle(cornerRadius: 9))
                    .overlay(RoundedRectangle(cornerRadius: 9).stroke(Color.cyan.opacity(0.30), lineWidth: 1))
                }.buttonStyle(.plain)
            }
        }
    }

    private func sectionIcon(_ item: String) -> String {
        switch item {
        case "MIX": return "slider.horizontal.3"
        case "EQ": return "chart.bar.xaxis"
        case "PARAM": return "point.3.connected.trianglepath.dotted"
        case "FX": return "sparkles"
        case "DYN": return "waveform.path"
        case "SPACE": return "circle.lefthalf.filled"
        case "SAVED": return "bookmark"
        default: return "point.3.connected.trianglepath.dotted"
        }
    }"""
if old_picker not in console:
    print("DSPConsoleView archive source preview (first 12000 chars):")
    print(console[:12000])
    raise SystemExit("DSPConsoleView section-picker source differs from the review snapshot; inspect preview before applying mixer UI changes")
console = replace_once(console, old_picker, new_picker, "Fixed DSP section grid")

# Correct the former duplicate DSP quick-toggle (it controlled Graphic EQ a second time).
console = replace_once(
    console,
    '                quickToggle("DSP", isOn: !eq.isBypassed) { eq.setBypassed(!eq.isBypassed) }',
    '                quickToggle("SPACE", isOn: effects.settings.stereo.isEnabled) { effects.update { $0.stereo.isEnabled.toggle() } }',
    "Mixer quick-toggle routing"
)

# Add per-module response plots and independent bypass controls to the mixer overview.
mixer_anchor = """            VStack(spacing: 8) {
                controlSlider(title: "MASTER PREAMP", value: Binding(get: { eq.preampDB }, set: { eq.setPreamp(db: $0) }), range: -24...12, unit: "dB")"""
mixer_add = """            LazyVGrid(columns: [GridItem(.flexible(), spacing: 8), GridItem(.flexible(), spacing: 8)], spacing: 8) {
                VStack(alignment: .leading, spacing: 6) {
                    DSPModuleGraph(title: "GRAPHIC EQ", detail: "10-band response", style: .graphicEQ, values: eq.gains, enabled: !eq.isBypassed)
                    Toggle("EQ", isOn: Binding(get: { !eq.isBypassed }, set: { eq.setBypassed(!$0) })).labelsHidden()
                }
                VStack(alignment: .leading, spacing: 6) {
                    DSPModuleGraph(title: "DYNAMICS", detail: "Compressor transfer curve", style: .dynamics, values: [dynamics.settings.compressor.thresholdDB, dynamics.settings.compressor.ratio], enabled: !dynamics.settings.isBypassed)
                    Toggle("DYN", isOn: Binding(get: { !dynamics.settings.isBypassed }, set: { v in dynamics.update { $0.isBypassed = !v } })).labelsHidden()
                }
                VStack(alignment: .leading, spacing: 6) {
                    DSPModuleGraph(title: "LIMITER", detail: "Output ceiling", style: .limiter, values: [limiter.settings.ceilingDB], enabled: limiter.settings.isEnabled)
                    Toggle("LIMIT", isOn: Binding(get: { limiter.settings.isEnabled }, set: { v in limiter.update { $0.isEnabled = v } })).labelsHidden()
                }
                VStack(alignment: .leading, spacing: 6) {
                    DSPModuleGraph(title: "STEREO SPACE", detail: "Mid / Side width", style: .stereo, values: [effects.settings.stereo.widthPercent, effects.settings.stereo.midGainDB, effects.settings.stereo.sideGainDB], enabled: effects.settings.stereo.isEnabled)
                    Toggle("SPACE", isOn: Binding(get: { effects.settings.stereo.isEnabled }, set: { v in effects.update { $0.stereo.isEnabled = v } })).labelsHidden()
                }
            }
            .padding(9)
            .background(.white.opacity(0.045), in: RoundedRectangle(cornerRadius: 12))

            VStack(spacing: 8) {
                controlSlider(title: "MASTER PREAMP", value: Binding(get: { eq.preampDB }, set: { eq.setPreamp(db: $0) }), range: -24...12, unit: "dB")"""
console = replace_once(console, mixer_anchor, mixer_add, "Mixer module graph bank")
console_path.write_text(console, encoding="utf-8")

print("EQApp DSP UI patch v3.5 applied: fixed-step PEQ controls, no-scroll section grid, four live module response panels and corrected SPACE toggle.")
