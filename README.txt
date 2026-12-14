# CMOS Inverter Monte Carlo and PCE Project
## Phase C–D Handover Documentation

### 1. Project Overview

This package contains the Python simulation function, LTspice circuit template, 45 nm PTM transistor models, and Phase D validation results.

The function evaluates the propagation delay of a CMOS inverter for specified NMOS and PMOS channel-length variations.

### 2. Function Specification

Main file: phaseC.py

Function:
    f(xi)

Input:
    xi = (xi1, xi2)

Both inputs are independent standard-normal variables.

Parameter order:
- xi1: NMOS channel length variation (Ln)
- xi2: PMOS channel length variation (Lp)

Output:
- Propagation delay (tp), in seconds.
- Returns NaN if the simulation fails.

### 3. Nominal Parameters and Variation

Nominal NMOS channel length:
    Ln0 = 45 nm

Nominal PMOS channel length:
    Lp0 = 45 nm

Independent variation rule:
    Ln = 45(1 + 0.05*xi1) nm
    Lp = 45(1 + 0.05*xi2) nm

The standard deviation of each channel length is 5% of its nominal value.

### 4. Required Files

- phaseC.py: Main Python simulation function.
- template.cir: LTspice circuit template.
- p045_cmos_models_tt.inc: Main PTM model include file.
- nmos_vtl_tt.inc: NMOS model.
- pmos_vtl_tt.inc: PMOS model.
- phaseC_runs.csv: Simulation run log.
- phaseD_noise_results.csv: Noise-test results.
- phaseD_timing_results.csv: Timing-test results.
- phaseD_sweep_results.csv: Sensitivity-sweep results.

Keep all three model files in the same directory as template.cir.

### 5. LTspice Setup on Another Laptop

Install LTspice and Python.

In phaseC.py, update LTSPICE_EXE to the location of LTspice.exe on the new computer.

In template.cir, update the .lib reference to the location of standard.mos on that computer.

The current computer uses:

LTspice executable:
C:\Users\Prateeksha B\AppData\Local\Programs\ADI\LTspice\LTspice.exe

Standard library:
C:\Users\Prateeksha B\AppData\Local\LTspice\lib\cmp\standard.mos

These paths are specific to the current computer and must not be assumed to exist on another computer.

### 6. How to Run

Open PowerShell in the project directory.

Run:

    python -c "from phaseC import f; print(f((0,0)), 'seconds')"

This evaluates the nominal circuit.

Expected nominal propagation delay:

    tp0 = 1.131032821e-11 seconds
        = 11.31032821 ps

The function can also be called from another Python script:

    from phaseC import f

    xi = (0, 0)
    tp = f(xi)

    print("Propagation delay:", tp, "seconds")

### 7. Phase D Validation Results

#### A. Noise Test

- Number of runs: 10
- All nominal delays: 11.31032821 ps at displayed precision.
- Observed spread: 0 ps at displayed precision.

#### B. Timing Test

20 measured runs were performed after one warm-up run.

- Average runtime: 1.172662 seconds
- Standard deviation: 0.332179 seconds
- Minimum runtime: 0.782311 seconds
- Maximum runtime: 1.750096 seconds

Estimated time for 100,000 simulations: approximately 32.57 hours.

This is an estimate based on the measured average runtime.

#### C. Sensitivity Sweep

Nominal propagation delay: 11.31032821 ps.

| Variation | NMOS delay (ps) | PMOS delay (ps) |
|---|---:|---:|
| -3 sigma | 8.66160636 | 7.21669379 |
| -1 sigma | 10.71060094 | 10.25706707 |
| Nominal | 11.31032821 | 11.31032821 |
| +1 sigma | 11.76062471 | 12.30007503 |
| +3 sigma | 12.47522358 | 14.14270297 |

All 25 combinations in the two-parameter sweep completed successfully.

Calculated relative sensitivities:
- NMOS: 0.92838
- PMOS: 1.80632

### 8. Failure Behaviour

If a simulation fails:
- The function prints an error message.
- The function returns NaN.
- The CSV log records status as FAILED.
- Runtime and available parameter values are recorded.
- Temporary simulation files are deleted where possible.

Successful simulations return the extracted propagation delay in seconds.

### 9. Results Log Format

The current phaseC_runs.csv contains:

- xi1
- xi2
- Ln_nm
- Lp_nm
- tp_seconds
- runtime_seconds
- status

Note: The current implementation does not log a random seed or a separate failure-flag column. The final logging format should be agreed with Person 3 before modifying the implementation.

### 10. Handover Status

Phase C simulation function: Completed.

Phase D noise test: Completed.

Phase D timing test: Completed.

Phase D sensitivity sweep: Completed.

Cross-computer portability test: Pending.

Milestone M1 should be marked ready only after another team member successfully runs the function on their own laptop and obtains a valid propagation-delay result.