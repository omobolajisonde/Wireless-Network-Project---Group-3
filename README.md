# UWB-Based Indoor Positioning System — Wireless Network Design

Wireless Networks Integrated Team Project, Fall 2026
College of Engineering, Hanyang University

**Group 3:** Omobolaji Sonde (2026255261), Waleed Khan (2026234486)

This repository holds the computational material behind our Final Project Report (Milestone 6): the scripts that reproduce the main operating-point calculations, the scripts that generate the report figures, the figures themselves, and the swept data.

## Project summary

We design the wireless network for a UWB indoor positioning system. A person carries a UWB tag, four fixed anchors per 14 m × 14 m zone measure distances with DS-TWR every 280 ms, and a master anchor in each zone forwards the ranging records over Ethernet to a localization computer running LS + UT-PSO. The floor is 28 m × 28 m (four zones).

| Requirement (Milestone 1) | Target | Final result |
|---|---|---|
| Ranging payload rate | 0.457 kbps | 27.2 kb/s goodput on the 110 kbps UWB link |
| Position reporting | 1 report/s | Periodic update every 280 ms |
| End-to-end delay | ≤ 1 s | ≈ 335 ms |
| Link (20 m, LOS) | margin ≥ 0 dB | 12.97 dB |
| Mobility capacity | utilization ≤ 70% | 17.9% CPU, 18.7% UWB |
| Handoff | stable, close to boundary | RSS + 3 dB margin, 1.2 m past boundary |

The dominant constraint is received power (link margin) under NLOS, not data rate.

## Repository structure

```
README.md                 this file
requirements.txt          Python dependencies
src/
  uwb_model.py            parameters and every model used in Milestones 1–5
  make_plots.py           generates the three parameter-sweep plots (report Figures 9–11)
  make_architecture.py    draws the system architecture (report Figure 1)
plots/
  fig1_system_architecture.png
  plot1_link_margin_vs_distance.png
  plot2_utilization_vs_tags.png
  plot3_handoff_vs_margin.png
results/
  plot1_link_margin_vs_distance.csv
  plot2_utilization_vs_tags.csv
  plot3_handoff_vs_margin.csv
```

## How to reproduce

Requires Python 3.9 or later.

```bash
pip install -r requirements.txt
python src/uwb_model.py          # prints the operating points used in the report
python src/make_plots.py         # writes plots/plot1–3 and results/*.csv
python src/make_architecture.py  # writes plots/fig1_system_architecture.png
```

`uwb_model.py` prints the base results for each milestone, for example the 12.97 dB link margin, 335 ms delay, 98 zone crossings per hour, 17.9% CPU utilization and the 8.20 m handoff point. Small differences in the last decimal place (for example −89.02 vs −89.03 dBm) come from the report rounding intermediate values in the handwritten working.

## Analysis plots (report Section V)

| Figure | Swept variable and range | Held fixed | Key result |
|---|---|---|---|
| 9 | Tag–anchor distance, 1–100 m | Channel 5, P_T = −14.32 dBm, S = −102 dBm | NLOS link fails beyond ≈ 28 m, or ≈ 11.2 m with an 8 dB shadow margin |
| 10 | Number of tags, 1–6 | 50 ms per record, 280 ms cycle, 52.4 ms airtime | Both resources exceed the 70% limit from 4 tags |
| 11 | Handoff margin H, 0–10 dB | Anchors 14 m apart, free-space RSS | Handoff moves from 7.0 m to 10.6 m; H = 3 dB gives 8.20 m |

## Main assumptions

DW1000 Channel 5 (499.2 MHz at 6489.6 MHz), transmit power at the −41.3 dBm/MHz limit, 0 dBi antennas, 6 dB noise figure, free-space propagation, a 10 dB NLOS obstruction, 1.2 m/s walking speed, 50 ms LS + UT-PSO processing per record and a 70% planning limit. The 110 kbps radio rate and 280 ms DS-TWR cycle come from Khan et al. (2026), submitted to IEEE Access. See report Section III for the full parameter table and Section VII for limitations.
