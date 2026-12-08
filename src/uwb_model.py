"""
Group 3 - UWB-Based Indoor Positioning System
Shared model and parameters used in Milestones 1-5 of the Wireless Networks
team project (Hanyang University, Fall 2026).

Every function here reproduces a calculation from the report, so the numbers
printed by `python src/uwb_model.py` match the final report.
"""
import math

# ---------------------------------------------------------------------------
# Parameters (see report Table 2)
# ---------------------------------------------------------------------------
C_LIGHT = 3e8               # speed of light, m/s
N0_DBM_HZ = -174.0          # thermal noise density at 290 K, dBm/Hz

# Milestone 1 - traffic
N_ANCHORS = 4               # fixed anchors per zone
BYTES_PER_RANGE = 4         # bytes per distance measurement (assumed)
T_CYCLE = 0.28              # DS-TWR ranging cycle, s (paper radio setting)

# Milestone 2 - link
B_HZ = 499.2e6              # DW1000 Channel 5 bandwidth, Hz
F_HZ = 6489.6e6             # DW1000 Channel 5 carrier, Hz
M_LEVELS = 2                # binary signalling (assumed)
PSD_MAX_DBM_MHZ = -41.3     # UWB transmit PSD limit, dBm/MHz
G_T_DBI = 0.0               # antenna gains (assumed)
G_R_DBI = 0.0
NF_DB = 6.0                 # receiver noise figure (assumed)
SENS_DBM = -102.0           # DW1000 sensitivity, 110 kbps, 1% PER, +/-10 ppm
R_PHY = 110e3               # radio data rate, bit/s
D_BASE = 20.0               # worst-case tag-anchor distance, m

# Milestones 2-3 - frame timing (DW1000, 110 kbps, 2048-symbol preamble)
T_FRAME_20B = 3.98e-3       # 20-byte ranging frame airtime, s
T_FRAME_31B = 4.70e-3       # 31-byte report frame airtime, s

# Milestone 4 - mobility
V_WALK = 1.2                # walking speed, m/s (assumed)
FLOOR_AREA = 28 * 28        # m^2 (four 14 m x 14 m zones)
L_BOUNDARY = 28 + 28        # internal zone-boundary length, m

# Milestone 5 - capacity and handoff
B_RECORD = 0.05             # LS + UT-PSO time per position record, s (assumed)
B_HANDOFF = 0.01            # computer time per handoff, s (assumed)
C_CPU = 3600.0              # processing time available per hour (1 core), s/h
U_LIMIT = 0.70              # planning utilization limit (assumed)
D_ANCHORS = 14.0            # master-anchor spacing between adjacent zones, m
SHADOW_DB = 8.0             # shadow margin, dB
OBSTRUCTION_DB = 10.0       # NLOS obstruction loss, dB (assumed)
H_MARGIN_DB = 3.0           # selected handoff margin, dB


# ---------------------------------------------------------------------------
# Milestone 1
# ---------------------------------------------------------------------------
def payload_rate():
    """Ranging-measurement payload rate in bit/s: R = N*S*8 / T."""
    return N_ANCHORS * BYTES_PER_RANGE * 8 / T_CYCLE


# ---------------------------------------------------------------------------
# Milestone 2
# ---------------------------------------------------------------------------
def tx_power_dbm():
    """P_T = PSD_max + 10 log10(B in MHz)."""
    return PSD_MAX_DBM_MHZ + 10 * math.log10(B_HZ / 1e6)


def fspl_db(d, f=F_HZ):
    """Free-space path loss, dB: 20 log10(4 pi d f / c)."""
    return 20 * math.log10(4 * math.pi * d * f / C_LIGHT)


def rx_power_dbm(d, extra_loss_db=0.0, f=F_HZ):
    """P_R = P_T + G_T + G_R - L_path - L_other."""
    return tx_power_dbm() + G_T_DBI + G_R_DBI - fspl_db(d, f) - extra_loss_db


def noise_dbm():
    """P_N = N0 + 10 log10(B) + NF."""
    return N0_DBM_HZ + 10 * math.log10(B_HZ) + NF_DB


def link_margin_db(d, extra_loss_db=0.0):
    """M_link = P_R - S."""
    return rx_power_dbm(d, extra_loss_db) - SENS_DBM


def nyquist_bps():
    return 2 * B_HZ * math.log2(M_LEVELS)


def shannon_bps(d, extra_loss_db=0.0):
    snr = 10 ** ((rx_power_dbm(d, extra_loss_db) - noise_dbm()) / 10)
    return B_HZ * math.log2(1 + snr)


# ---------------------------------------------------------------------------
# Milestone 3
# ---------------------------------------------------------------------------
def e2e_delay_ms(t_proc=0.05):
    """D_e2e = cycle + UWB tx + 2 Ethernet hops + switch + processing."""
    eth = 2 * (66 * 8 / 100e6)
    return (T_CYCLE + T_FRAME_31B + eth + 0.01e-3 + t_proc) * 1e3


# ---------------------------------------------------------------------------
# Milestone 4
# ---------------------------------------------------------------------------
def crossing_rate(v=V_WALK, n_users=1):
    """lambda_cross = v rho L / pi, events/s."""
    rho = n_users / FLOOR_AREA
    return v * rho * L_BOUNDARY / math.pi


# ---------------------------------------------------------------------------
# Milestone 5
# ---------------------------------------------------------------------------
def records_per_hour():
    return 3600 / T_CYCLE


def cpu_utilization(n_tags=1, b_record=B_RECORD):
    """u = W / C with W = sum(lambda_i b_i)."""
    w = n_tags * (records_per_hour() * b_record + crossing_rate() * 3600 * B_HANDOFF)
    return w / C_CPU


def uwb_utilization(n_tags=1):
    """UWB channel load per zone: N_LU * t_air / 3600."""
    t_air = 12 * T_FRAME_20B + T_FRAME_31B
    return n_tags * records_per_hour() * t_air / 3600


def k_const():
    """P_r(d) = K - 20 log10 d, with K = P_T - 20 log10(4 pi f / c)."""
    return tx_power_dbm() - 20 * math.log10(4 * math.pi * F_HZ / C_LIGHT)


def handoff_position(h_db, spacing=D_ANCHORS):
    """Margin rule P_t - P_s = H: x / (D - x) = 10^(H/20)."""
    r = 10 ** (h_db / 20)
    return spacing * r / (1 + r)


def threshold_dbm():
    return SENS_DBM + SHADOW_DB + OBSTRUCTION_DB


if __name__ == "__main__":
    print("M1 payload rate         : %.1f bit/s" % payload_rate())
    print("M2 transmit power       : %.2f dBm" % tx_power_dbm())
    print("M2 path loss at 20 m    : %.2f dB" % fspl_db(D_BASE))
    print("M2 received power       : %.2f dBm" % rx_power_dbm(D_BASE))
    print("M2 noise power          : %.2f dBm" % noise_dbm())
    print("M2 link margin (LOS)    : %.2f dB" % link_margin_db(D_BASE))
    print("M2 link margin (NLOS)   : %.2f dB" % link_margin_db(D_BASE, OBSTRUCTION_DB))
    print("M2 Nyquist / Shannon    : %.1f / %.1f Mb/s" % (nyquist_bps() / 1e6, shannon_bps(D_BASE) / 1e6))
    print("M3 end-to-end delay     : %.0f ms" % e2e_delay_ms())
    print("M4 crossing rate        : %.4f /s = %.0f /h" % (crossing_rate(), crossing_rate() * 3600))
    print("M5 CPU / UWB utilization: %.1f%% / %.1f%%" % (100 * cpu_utilization(), 100 * uwb_utilization()))
    print("M5 RSS constant K       : %.2f dBm" % k_const())
    print("M5 handoff, H = 3 dB    : x = %.2f m" % handoff_position(H_MARGIN_DB))
    x_th = 10 ** ((k_const() - threshold_dbm()) / 20)
    print("M5 threshold point      : x = %.1f m (T_h = %.0f dBm)" % (x_th, threshold_dbm()))
