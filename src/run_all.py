"""Run the whole pipeline: python src/run_all.py"""
import charts
import clean_data
import dashboard
import summary
from analysis import compute_lean
from config import LEAN_CSV, OUTPUT, ROOT
from validate import validate


def main() -> None:
    print("1/5 Cleaning data")
    clean = clean_data.run()
    print("2/5 Validating")
    validate(clean)
    print("3/5 Calculating partisan lean")
    lean = compute_lean(clean)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    lean.to_csv(LEAN_CSV, index=False, float_format="%.4f")
    print("4/5 Drawing charts and dashboard")
    charts.run(lean)
    dashboard.run(lean)
    print("5/5 Writing summary")
    summary.run(lean)
    print(f"Done. Outputs are in {OUTPUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
