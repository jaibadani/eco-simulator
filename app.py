"""streamlit run app.py"""
import pandas as pd, streamlit as st
from eco import Params, World

st.title("Eco: what happens when the repo rate changes?")
citizens = st.sidebar.select_slider("Citizens", [20_000, 40_000, 100_000, 200_000], 40_000)
seed = st.sidebar.number_input("Random seed", 0, 999, 0)
start = st.sidebar.slider("Repo rate before (%)", 3.0, 8.0, 5.5, 0.25)
to = st.sidebar.slider("Repo rate after (%)", 3.0, 12.0, 6.0, 0.25)
months = st.sidebar.slider("Months to watch", 12, 60, 36)


@st.cache_resource(show_spinner="Building a calm world...", max_entries=3)
def calm(citizens, seed, start):
    return World(Params(citizens=citizens, seed=seed, repo=start / 100)).calibrate(240)


base = calm(citizens, seed, start)
a, b = base.branch(), base.branch()
stay = pd.DataFrame([a.step(start / 100) for _ in range(months)])
move = pd.DataFrame([b.step(to / 100) for _ in range(months)])
for d in (stay, move): d["month"] = range(1, months + 1)

y = slice(max(months - 12, 0), months)
diff = lambda k: move[k][y].mean() - stay[k][y].mean()
c = st.columns(3)
c[0].metric("Borrowers missing an EMI, last year", f"{move.missed[y].mean():.2%}", f"{diff('missed') * 100:+.2f} points", "inverse")
c[1].metric("Unemployment, last year", f"{move.unemployment[y].mean():.2%}", f"{diff('unemployment') * 100:+.2f} points", "inverse")
c[2].metric("Bank failures", int(move.failures.sum()), int(move.failures.sum() - stay.failures.sum()), "inverse")

names = {"missed": "Share of borrowers missing an EMI", "bad_loans": "Bad loans, share of household loans",
         "unemployment": "Unemployment", "capital": "Bank capital ratio", "new_loans": "New household loans (rupees, constant prices)"}
for k, label in names.items():
    st.subheader(label)
    st.line_chart(pd.DataFrame({f"stays at {start}%": stay[k].values, f"moves to {to}%": move[k].values}, index=stay.month))
st.caption("One pair of simulated worlds. A single seed is noisy: use `python -m eco.experiment` for averages over many seeds.")
