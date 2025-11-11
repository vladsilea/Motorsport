# 🏎️ Learn Fast F1

This Python project analyzes and visualizes Formula 1 telemetry data using the [`FastF1`](https://theoehrly.github.io/Fast-F1/) library.  
It compares two drivers’ laps during a qualifying session, generates telemetry dashboards, and visualizes performance differences between drivers and teams.

---

## 🚀 Features

### 📊 Telemetry Comparison
- Compares two drivers (e.g., `VER` vs `LEC`) on key parameters:
  - Speed  
  - Throttle and brake input  
  - RPM  
  - Gear selection  
  - Delta time across the lap  

### 🏁 Performance Overview
- Bar charts showing:
  - **Fastest lap deltas** between all drivers  
  - **Team performance** (best driver per team)

### 🗺️ Mini-Sector Map
- Divides the circuit into small segments (*mini-sectors*)  
- Colors each segment by which driver was faster  
- Provides a clear visual overview of who leads in each part of the track

---

## ⚙️ Requirements

Install Python 3 and the following packages:

```bash
pip install fastf1 matplotlib numpy pandas
