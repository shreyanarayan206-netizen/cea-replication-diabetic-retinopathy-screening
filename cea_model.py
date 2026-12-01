"""Simplified replication of the cost-effectiveness analysis in:
Purohit N, Gupta PC, Buttan S, et al. Optimizing Diabetic Retinopathy
Screening at Primary Health Centres in India: A Cost-Effectiveness
Analysis. PharmacoEconomics-Open. 2025;9(4):627-638.
Original open-access Excel model: https://osf.io/ps6br/

This is an educational reimplementation with an aggregated 4-state Markov
model (no DR, VTDR, blindness, death). It compares usual care with annual
tele-supported screening in diabetics with >=5 years disease duration.
Results are approximate; see README for the comparison with published values.
"""
import numpy as np
import pandas as pd
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load_inputs():
    df = pd.read_csv(os.path.join(BASE, "data", "inputs.csv"))
    vals = df.set_index("parameter")["value"]
    return pd.to_numeric(vals, errors="coerce").fillna(vals)

def run_markov(treated_frac, screen_cost_annual, p, max_cycles=60):
    """Cohort Markov trace. States: no_dr, dr (VTDR), blind, death."""
    u = {"no_dr": p["utility_no_dr"], "dr": p["utility_dr"], "blind": p["utility_blind"]}
    c = {"no_dr": p["cost_no_dr_annual"], "dr": p["cost_dr_annual"], "blind": p["cost_blind_annual"]}
    inc = p["incidence_vtdr"]
    prog_u, prog_t = p["progression_blind_untreated"], p["progression_blind_treated"]
    m_blind, m_diab = p["mortality_multiplier_blindness"], p["mortality_multiplier_diabetes"]
    base_mort, growth = p["background_mortality"], 0.045
    disc = p["discount_rate"]

    state = np.array([1.0, 0.0, 0.0, 0.0])
    tc = tq = tly = tblind = 0.0
    for t in range(max_cycles):
        age_mort = base_mort * (1 + growth * t)
        md, mb = age_mort * m_diab, age_mort * m_blind
        p_dr_blind = treated_frac * prog_t + (1 - treated_frac) * prog_u
        T = np.zeros((4, 4))
        T[0, 0] = (1 - inc) * (1 - md); T[0, 1] = inc * (1 - md); T[0, 3] = md
        T[1, 1] = (1 - p_dr_blind) * (1 - md); T[1, 2] = p_dr_blind * (1 - md); T[1, 3] = md
        T[2, 2] = 1 - mb; T[2, 3] = mb
        T[3, 3] = 1.0
        state = state @ T
        alive = state[0] + state[1] + state[2]
        ann_cost = state[0]*c["no_dr"] + state[1]*c["dr"] + state[2]*c["blind"] + screen_cost_annual*alive
        ann_qaly = state[0]*u["no_dr"] + state[1]*u["dr"] + state[2]*u["blind"]
        df = (1 + disc) ** -(t + 1)
        tc += ann_cost * df; tq += ann_qaly * df; tly += alive * df; tblind += state[2] * df
    return tly, tq, tc, tblind

def main():
    p = load_inputs()
    # Treated fraction under each strategy (decision-tree part, simplified)
    usual = (p["usualcare_opportunistic_dx"] * (1 - p["loss_followup_diagnosis"])
             * (1 - p["loss_followup_treatment"]))
    tele = (p["screening_coverage"] * p["screening_sensitivity"]
            * (1 - p["loss_followup_diagnosis"]) * (1 - p["loss_followup_treatment"]))

    ly_u, q_u, c_u, b_u = run_markov(usual, 0.0, p)
    ly_t, q_t, c_t, b_t = run_markov(tele, p["screen_cost_annual_pc"], p)
    icer = (c_t - c_u) / (q_t - q_u)

    rows = [
        {"Strategy": "Usual care", "Life years": round(ly_u, 3), "QALYs": round(q_u, 3),
         "Cost per person (US$)": round(c_u, 0), "Blind years": round(b_u, 3),
         "ICER (US$/QALY)": ""},
        {"Strategy": "Tele-supported screening (diabetes >=5 yrs)", "Life years": round(ly_t, 3),
         "QALYs": round(q_t, 3), "Cost per person (US$)": round(c_t, 0),
         "Blind years": round(b_t, 3), "ICER (US$/QALY)": round(icer, 0)},
    ]
    results = pd.DataFrame(rows)
    print("=== Replication results (simplified 4-state Markov model) ===")
    print(results.to_string(index=False))
    wtp = p["wtp_threshold"]
    verdict = "COST-EFFECTIVE" if icer < wtp else "NOT cost-effective"
    print(f"\nWTP threshold: US${wtp:,.0f} (GDP per capita) -> Tele-supported screening is {verdict}")
    print(f"Blindness years averted per patient: {b_u - b_t:.3f} (published: 0.105-0.145)")

    out = os.path.join(BASE, "results", "replication_results.csv")
    results.to_csv(out, index=False)
    print(f"\nSaved: results/replication_results.csv")

if __name__ == "__main__":
    main()
