import sys
from src.orchestrator.orchestrator import Orchestrator

def main() -> None:
    if len(sys.argv) < 2:
        query = "Analyze ROAS drop"
    else:
        query = sys.argv[1]

    orch = Orchestrator("config/config.yaml")
    result = orch.run(query)
    print("Analysis complete. Outputs written to:")
    for k, v in result.items():
        print(f" - {k}: {v}")

if __name__ == "__main__":
    main()
