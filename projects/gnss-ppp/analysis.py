"""Analyze independently computed ENU errors; not a PPP solver."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("--output", default="results")
    args = parser.parse_args()
    df = pd.read_csv(args.input)
    cols = ["east_m", "north_m", "up_m"]
    if df.empty or not set(cols + ["session"]).issubset(df.columns):
        raise ValueError("Provide actual PPP-derived ENU errors and session IDs.")
    a = df[cols].to_numpy(dtype=float)
    if not np.isfinite(a).all():
        raise ValueError("All errors must be finite.")
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    df["horizontal_m"] = np.hypot(a[:,0], a[:,1])
    df.to_csv(out / "errors.csv", index=False)
    pd.DataFrame([{"sessions": len(df), "horizontal_rmse_m": np.sqrt(np.mean(a[:,0]**2+a[:,1]**2)), "vertical_rmse_m": np.sqrt(np.mean(a[:,2]**2))}]).to_csv(out / "metrics.csv", index=False)
    ax = df.set_index("session")[["horizontal_m", "up_m"]].plot(marker="o")
    ax.set_ylabel("Error (m)")
    plt.tight_layout()
    plt.savefig(out / "errors.png", dpi=160)

if __name__ == "__main__":
    main()
