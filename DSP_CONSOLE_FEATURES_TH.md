# DSP Digital Sound Console (ภาษาไทย)

เพิ่มแท็บ Console เป็นหน้าควบคุม DSP แบบ Digital Sound Console โดยเชื่อมกับ DSP Nodes เดิมของ EQApp

- MIX: มิเตอร์ Peak ซ้าย/ขวา, True Peak, Clip indicator, EQ/Dynamics/Limiter quick toggles, Master Preamp และ Limiter Ceiling
- EQ: Graphic EQ 10 แบนด์และ Preamp/Headroom ปรับแบบเรียลไทม์
- PARAM: ทางลัดไป Parametric EQ เดิม
- FX: ทางลัดไป Effects Rack เดิม
- DYN: Dynamics bypass, Compressor Threshold/Ratio และ Limiter
- SPACE: Stereo Widener, Width, Mid Gain, Side Gain
- SAVED: ทางลัดไป Presets
- SIGNAL: แสดงลำดับสัญญาณจริงตาม AudioEngineManager

ข้อจำกัด: DSP ทำงานเฉพาะเสียงที่เล่นผ่าน AVAudioEngine ของ EQApp ไม่ใช่เสียงระบบหรือเสียงจาก YouTube WKWebView
