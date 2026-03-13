# Discrete Event Simulation — Multi-Channel Customer Service Centre

**Module:** Simulation Techniques  
**Degree:** BSc Computer Science and Digitization

---

## Overview

This project implements a Discrete Event Simulation (DES) of a multi-channel customer service centre using Python and SimPy. The system models three communication channels — phone, email, and live chat — competing for limited agent resources under varying demand conditions.

Three scenarios are evaluated and compared using key performance indicators (KPIs).

---

## Scenarios

| Scenario | Description |
|----------|-------------|
| Baseline | Normal operating conditions with standard staffing |
| Peak Demand | Arrival rates increased by 50%, staffing unchanged |
| Improvement | Peak demand + one additional digital agent |

---

## Key Performance Indicators

- Average Waiting Time
- 95th Percentile Waiting Time
- Abandonment Rate (%)
- Average System Time

---

## Results Summary

| Scenario | Avg Wait (min) | 95th Pct (min) | Abandonment (%) | Avg System Time (min) |
|----------|---------------|----------------|-----------------|----------------------|
| Baseline | 3.61 | 10.12 | 72.03 | 11.84 |
| Peak Demand | 5.00 | 8.43 | 97.14 | 11.52 |
| Improvement | 5.19 | 11.82 | 94.02 | 13.12 |

Peak demand significantly increases waiting time and abandonment. The improvement scenario (additional digital agent) reduces abandonment but does not fully restore baseline performance.

---

## Files

| File | Description |
|------|-------------|
| `simulation_service_centre.py` | Full Python simulation — all scenarios, KPI calculation, visualizations |
| `report.pdf` | Full assignment report with conceptual model, results, and recommendations |

---

## How to Run

```bash
pip install simpy numpy pandas matplotlib
python simulation_service_centre.py
```

Or open in Google Colab:  
https://colab.research.google.com/drive/1snhbMvXGC-5_6GZSKfj_Aqde24BhlSRo

---

## Technologies

- Python · SimPy · NumPy · Pandas · Matplotlib
- 
