import os
import uuid
import re
import csv
import time
import math
import subprocess

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TEMPLATE_FILE = os.path.join(BASE_DIR, "template.cir")

RESULTS_DIR = os.path.join(BASE_DIR, "results")

LTSPICE_EXE = (
    r"C:\Users\Prateeksha B\AppData\Local\Programs"
    r"\ADI\LTspice\LTspice.exe"
)

LOG_FILE = os.path.join(BASE_DIR, "phaseC_runs.csv")

os.makedirs(RESULTS_DIR, exist_ok=True)


# ==========================================
# 2. GENERATE NETLIST
# ==========================================

def generate_netlist(xi1, xi2):

    Ln0 = 45e-9
    Lp0 = 45e-9

    variation = 0.05

    Ln = Ln0 * (1 + variation * xi1)
    Lp = Lp0 * (1 + variation * xi2)

    if Ln <= 0 or Lp <= 0:
        raise ValueError("Invalid transistor length")

    with open(TEMPLATE_FILE, "r") as file:
        netlist = file.read()

    netlist = netlist.replace("__LN__", f"{Ln:.12g}")
    netlist = netlist.replace("__LP__", f"{Lp:.12g}")

    if "__LN__" in netlist or "__LP__" in netlist:
        raise ValueError("Placeholder replacement failed")

    run_id = str(uuid.uuid4())

    output_file = os.path.join(
        RESULTS_DIR,
        f"run_{run_id}.cir"
    )

    with open(output_file, "w") as file:
        file.write(netlist)

    return output_file, Ln, Lp


# ==========================================
# 3. EXTRACT PROPAGATION DELAY
# ==========================================

def extract_tp(log_file):

    with open(log_file, "r") as file:
        text = file.read()

    match = re.search(
        r"(?im)^\s*tp\s*:\s*.*?=\s*"
        r"([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)",
        text
    )

    if match is None:
        return float("nan")

    return float(match.group(1))


# ==========================================
# 4. LOG SIMULATION RESULTS
# ==========================================

def save_result(xi1, xi2, Ln, Lp, tp, runtime, status):

    file_exists = os.path.exists(LOG_FILE)

    with open(LOG_FILE, "a", newline="") as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "xi1",
                "xi2",
                "Ln_nm",
                "Lp_nm",
                "tp_seconds",
                "runtime_seconds",
                "status"
            ])

        writer.writerow([
            xi1,
            xi2,
            Ln * 1e9,
            Lp * 1e9,
            tp,
            runtime,
            status
        ])


# ==========================================
# 5. MAIN FUNCTION f(xi)
# ==========================================

def f(xi):

    xi1, xi2 = xi

    Ln = float("nan")
    Lp = float("nan")
    tp = float("nan")

    netlist_file = None
    log_file = None

    start_time = time.perf_counter()

    try:

        # Check files

        if not os.path.isfile(TEMPLATE_FILE):
            raise FileNotFoundError("template.cir not found")

        if not os.path.isfile(LTSPICE_EXE):
            raise FileNotFoundError("LTspice executable not found")

        # Generate netlist

        netlist_file, Ln, Lp = generate_netlist(xi1, xi2)

        log_file = os.path.splitext(netlist_file)[0] + ".log"

        # Run LTspice

        result = subprocess.run(
            [LTSPICE_EXE, "-b", netlist_file],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            timeout=120
        )

        # Check log file

        if not os.path.isfile(log_file):
            raise RuntimeError("LTspice did not generate a log file")

        # Extract tp

        tp = extract_tp(log_file)

        if not math.isfinite(tp):
            raise RuntimeError("Propagation delay not found in log")

        status = "SUCCESS"

    except Exception as error:

        print("Simulation failed:", error)

        status = "FAILED"

        tp = float("nan")

    finally:

        runtime = time.perf_counter() - start_time

        # Save results separately

        save_result(
            xi1, xi2, Ln, Lp, tp, runtime, status
        )

        # Delete temporary files

        if netlist_file is not None:

            base = os.path.splitext(netlist_file)[0]

            for extension in [
                ".cir",
                ".log",
                ".raw",
                ".net",
                ".op.raw",
                ".op.log"
            ]:

                filename = base + extension

                if os.path.exists(filename):

                    try:
                        os.remove(filename)

                    except OSError:
                        print("Could not delete:", filename)

    return tp


# ==========================================
# 6. TEST THE FUNCTION
# ==========================================

if __name__ == "__main__":

    print("\nTesting nominal circuit...\n")

    tp0 = f((0, 0))

    print("\nResults")
    print("-------------------------")

    print("Nominal NMOS length: 45 nm")
    print("Nominal PMOS length: 45 nm")

    print("Propagation delay:", tp0, "seconds")

    if math.isfinite(tp0):

        print("Propagation delay:", tp0 * 1e12, "ps")

        print("\nPHASE C FUNCTION WORKING!")

    else:

        print("\nSimulation unsuccessful. Check phaseC_runs.csv")
