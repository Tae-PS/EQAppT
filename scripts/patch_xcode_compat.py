from pathlib import Path

# Keep the generated iOS project compatible with the current Xcode SDK.
autoeq = Path("UI/Presets/AutoEqBrowserView.swift")
source = autoeq.read_text(encoding="utf-8")
old = 'ContentUnavailableView.search(text: catalog.query.isEmpty ? "กรอง" : catalog.query)'
new = """VStack(spacing: 8) {
                              Image(systemName: "magnifyingglass")
                                  .font(.largeTitle)
                                  .foregroundStyle(.secondary)
                              Text(catalog.query.isEmpty ? "ไม่มีข้อมูล" : "ไม่พบผลลัพธ์สำหรับ \\(catalog.query)")
                                  .foregroundStyle(.secondary)
                          }
                          .frame(maxWidth: .infinity, minHeight: 120)"""
if old not in source:
    raise SystemExit("AutoEqBrowserView: expected iOS compatibility anchor not found")
autoeq.write_text(source.replace(old, new, 1), encoding="utf-8")

measurement = Path("Audio/Measurement/MeasurementEngine.swift")
source = measurement.read_text(encoding="utf-8")
old_mode = "enum MeasurementMode: String, CaseIterable, Identifiable {"
if old_mode not in source:
    raise SystemExit("MeasurementMode declaration not found")
source = source.replace(
    old_mode,
    "enum MeasurementMode: String, CaseIterable, Identifiable, Codable {",
    1
)

old_phase = """    enum Phase: Equatable {
                  case idle
                  case preparing
                  case measuring(progress: Double)
                  case processing
                  case done(MeasurementResult)
                  case failed(String)
              }"""
new_phase = """    enum Phase: Equatable {
                  case idle
                  case preparing
                  case measuring(progress: Double)
                  case processing
                  case done(MeasurementResult)
                  case failed(String)

                  static func == (lhs: Phase, rhs: Phase) -> Bool {
                      switch (lhs, rhs) {
                      case (.idle, .idle), (.preparing, .preparing), (.processing, .processing):
                          return true
                      case let (.measuring(a), .measuring(b)):
                          return a == b
                      case let (.done(a), .done(b)):
                          return a.id == b.id
                      case let (.failed(a), .failed(b)):
                          return a == b
                      default:
                          return false
                      }
                  }
              }"""
if old_phase not in source:
    lines = source.splitlines()
    indexes = [i for i, line in enumerate(lines) if "enum Phase" in line or "case done(" in line]
    for index in indexes:
        print("\\n".join(f"{n + 1}: {lines[n]}" for n in range(max(0, index - 4), min(len(lines), index + 14))))
        print("---")
    raise SystemExit("MeasurementEngine.Phase declaration differs from the expected compatibility anchor")
source = source.replace(old_phase, new_phase, 1)
if "import Darwin" not in source:
    if "import Combine" in source:
        source = source.replace("import Combine", "import Combine\\nimport Darwin", 1)
    else:
        source = "import Darwin\\n" + source
old_log = "log(f / a.frequency) / log(b.frequency / a.frequency)"
if old_log not in source:
    raise SystemExit("MeasurementEngine logarithm expression not found")
source = source.replace(
    old_log,
    "Darwin.log(f / a.frequency) / Darwin.log(b.frequency / a.frequency)",
    1
)
measurement.write_text(source, encoding="utf-8")
print("Applied Xcode compatibility fixes.")
