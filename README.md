# ADSim Explainable Statistical Evaluation

`adsim_ese` is a framework for the **Explainable Statistical Evaluation (ESE)** of ADSim simulations.

Its purpose is to systematically explore and explain relationships between configurable simulation parameters, intermediate system behavior, and resulting key performance indicators (KPIs), including potentially safety-relevant outcomes.

> **Status:** This repository is in the conceptual and initial implementation phase. The interfaces, configuration structure, statistical methods, and repository architecture described below are preliminary and will be refined iteratively using representative ADSim use cases.

## Current Development Strategy

The implementation follows the principle:

> **Methodological vertical slice before functional completeness.**

The first objective is deliberately small:

> **ESE shall turn a single ADSim scenario into a reproducible experiment.**

### Milestone v0.1 - Single Reproducible Run

ESE v0.1 establishes the minimal end-to-end experiment workflow:

```text
experiment YAML
    -> resolved configuration
    -> generic ESE runner
    -> dynamic run_simulation(config)
    -> structured result
    -> self-contained evidence package
```

The current reference implementation supports:

- loading a YAML experiment definition,
- minimal configuration validation,
- dynamically loading a simulation entry point,
- executing one `run_simulation(config)` adapter,
- returning structured parameters, intermediate observations, KPIs, and metadata,
- retaining the experiment definition and resolved configuration,
- storing the structured result and run metadata,
- recording the random seed and UTC execution timestamp,
- a reproducibility smoke test for identical configuration and seed.

A run produces an evidence package of the form:

```text
results/<experiment>/<run_id>/
+-- experiment.yaml
+-- resolved_config.yaml
+-- result.json
+-- metadata.json
```

The v0.1 smoke simulation is intentionally simple and is used only to validate the ESE execution method independently of a specific ADSim use case.

Parameter sweeps, statistical evaluation, visualization, and reporting are intentionally deferred to subsequent milestones.

### Milestone v0.2 - Controlled Repetitions

ESE v0.2 extends the single reproducible run to a reproducible experiment consisting of controlled repetitions.

An experiment may define:

```yaml
experiment:
  name: ese_v02_repetitions
  repetitions: 3
  base_seed: 42
```

ESE deterministically resolves this experiment into concrete run configurations:

```text
experiment
    -> repetition 1, seed 42
    -> repetition 2, seed 43
    -> repetition 3, seed 44
```

Each repetition is executed independently and receives its own evidence package. The original `experiment.yaml` retains the experiment-level definition, while each `resolved_config.yaml` records the concrete repetition number and seed used for that run.

The v0.2 implementation therefore adds:

- deterministic resolution of experiment repetitions,
- deterministic derivation of per-run seeds from `base_seed`,
- individual evidence packages for each repetition,
- explicit repetition and seed traceability,
- backward compatibility with v0.1 single-run configurations,
- an automated test for deterministic repetition resolution.

Statistical evaluation, visualization, and reporting remain intentionally deferred to subsequent milestones.

### Milestone v0.3 - Parameter Sweeps

ESE v0.3 extends controlled repetitions to systematic parameter variation.

An experiment may define multiple sweep factors:

```yaml
sweep:
  initial_speed_mps:
    - 10.0
    - 15.0
  impairment_level:
    - 0.0
    - 0.5
    - 1.0
```

ESE resolves the Cartesian product of all factor values and combines each parameter combination with the configured repetitions.

For two speed values, three impairment levels, and two repetitions, ESE therefore resolves:

```text
2 x 3 parameter combinations x 2 repetitions = 12 runs
```

The same repetition uses the same deterministic seed across all parameter combinations. This supports paired comparisons between parameter settings while reducing variation caused solely by different random realizations.

Each resolved run records:

- an experiment-wide run index,
- the concrete parameter values,
- the repetition number,
- the deterministic seed,
- its individual evidence package.

The v0.3 implementation therefore adds:

- generic Cartesian parameter sweeps,
- deterministic ordering of resolved parameter combinations,
- experiment-wide run indices,
- paired deterministic seeds across parameter combinations,
- compatibility with v0.1 single runs and v0.2 repetitions,
- an automated test for deterministic parameter-sweep resolution.

Statistical evaluation, visualization, and reporting remain intentionally deferred to subsequent milestones.

### Milestone v0.4 - Experiment Result Table

ESE v0.4 consolidates the individual evidence packages of one experiment into a deterministic experiment-level result table.

After all resolved runs have completed successfully, ESE creates:

```text
results.csv
```

in the experiment output directory.

The result table contains one row per resolved run and combines experiment execution information with structured simulation results.

Columns include:

- `run`
- `repetition`
- `seed`
- `parameters.*`
- `intermediate.*`
- `kpis.*`

For example:

```text
run,repetition,seed,parameters.initial_speed_mps,intermediate.aeb_triggered,kpis.collision_occurred
1,1,42,10.0,True,False
2,2,43,10.0,True,False
```

The table is derived from the existing evidence packages:

```text
resolved_config.yaml + result.json -> results.csv
```

The individual run evidence remains the primary evidence. `results.csv` is a derived experiment-level artifact and can therefore be regenerated from the stored evidence packages.

The v0.4 implementation adds:

- generic consolidation of individual run evidence,
- deterministic run ordering,
- dotted column names for parameters, intermediate observations, and KPIs,
- automatic generation of `results.csv` after successful experiment execution,
- an automated consolidation test,
- compatibility with the v0.1-v0.3 execution workflow.

Statistical aggregation, visualization, and inferential evaluation remain intentionally deferred to subsequent milestones.

### Milestone v0.5 - Descriptive Aggregation

ESE v0.5 aggregates repeated runs of the same parameter combination into a deterministic descriptive experiment summary.

After `results.csv` has been created, ESE automatically creates:

```text
summary.csv
```

in the experiment output directory.

Runs are grouped by their complete `parameters.*` combination.

For numerical `kpis.*`, ESE reports:

- `count`
- `mean`
- `min`
- `max`

For boolean `kpis.*`, ESE reports:

- `count`
- `true_count`
- `true_rate`

For example:

```text
parameters.impairment_level,kpis.stopping_distance_m.count,kpis.stopping_distance_m.mean,kpis.collision_occurred.true_rate
0.0,3,20.5,0.0
0.5,3,22.5,1.0
```

The experiment artifact chain is therefore:

```text
run evidence -> results.csv -> summary.csv
```

The individual run evidence remains the primary evidence. `results.csv` remains the run-level experiment table, while `summary.csv` is a derived descriptive summary that can be regenerated from `results.csv`.

The v0.5 implementation adds:

- grouping by complete parameter combinations,
- descriptive aggregation of numerical KPIs,
- event-rate aggregation of boolean KPIs,
- automatic generation of `summary.csv` after `results.csv`,
- a deterministic seed-dependent aggregation smoke experiment,
- an automated aggregation test including a mixed boolean outcome.

Non-numerical and non-boolean KPIs remain available in `results.csv` but are not aggregated in v0.5.

Standard deviation, confidence intervals, significance tests, visualization, and inferential statistical evaluation remain intentionally deferred to subsequent milestones.

### Milestone v0.6 - Nested Configuration Sweeps

ESE v0.6 extends parameter sweeps beyond flat entries under `parameters`.

Sweep factors may now address existing nested configuration values using dotted paths.

For example:

```yaml
sweep:
  vehicles.ego.controller.reaction_delay_s:
    - 0.0
    - 0.5

  vehicles.crossing.start_delay_s:
    - 0.0
    - 1.0
```

Each dotted path must already exist in the base experiment configuration.

Invalid paths are rejected explicitly instead of silently creating new configuration structures.

Existing flat sweep syntax remains backward-compatible:

```yaml
sweep:
  initial_speed_mps:
    - 10.0
    - 15.0
```

Flat sweep names are interpreted as entries below `parameters`.

For every resolved run, ESE records the effective sweep factors under:

```yaml
experiment:
  factors:
    parameters.initial_speed_mps: 10.0
```

or, for nested configuration sweeps:

```yaml
experiment:
  factors:
    vehicles.ego.controller.reaction_delay_s: 0.5
```

These factors are propagated into the derived result table as `factors.*` columns.

For example:

```text
factors.vehicles.ego.controller.reaction_delay_s
```

When factor columns are present, `summary.csv` groups repeated runs by `factors.*`.

For experiments without explicit factors, v0.5 behaviour remains unchanged and grouping falls back to `parameters.*`.

The v0.6 implementation therefore adds:

- dotted-path nested configuration sweeps,
- explicit rejection of invalid sweep paths,
- backward-compatible flat `parameters` sweeps,
- canonical `experiment.factors` evidence,
- `factors.*` columns in `results.csv`,
- factor-based grouping in `summary.csv`,
- a deterministic nested-configuration end-to-end smoke experiment.

This capability was motivated by the ADSim Urban Digital Twin use case, where scientifically meaningful factors such as controller reaction delay are part of the nested scenario configuration rather than a separate flat parameter block.


### Milestone v0.7 - Simulation Result Contract

ESE v0.7 formalizes the simulation result contract based on the first
integration with a real ADSim use case.

The methodological evaluation chain is:

```text
controlled factors / parameters
        ->
intermediate observations
        ->
outcome KPIs
```

The three result sections have distinct meanings:

- `parameters` describe controlled or resolved simulation inputs.
- `intermediate` contains observable states and mechanisms that explain
  how parameter changes propagate through the simulated system.
- `kpis` contains task- or outcome-oriented evaluation measures.

Result sections may be nested. ESE recursively converts nested structures
to dotted experiment-table columns.

For example:

```python
{
    "intermediate": {
        "sensor_state": {
            "coverage_ratio_mean": 0.725,
            "coverage_ratio_max": 0.825,
            "evaluated_frames": 256,
        }
    }
}
```

becomes:

```text
intermediate.sensor_state.coverage_ratio_mean
intermediate.sensor_state.coverage_ratio_max
intermediate.sensor_state.evaluated_frames
```

Numerical and boolean `intermediate.*` observations are descriptively
aggregated in `summary.csv`, analogous to numerical and boolean
`kpis.*`.

This preserves the semantic distinction between explanatory observations
and outcome KPIs while allowing both levels to be evaluated
statistically.

A representative reference chain is:

```text
rain severity
    ->
sensor-state image coverage
    ->
perception behaviour
    ->
AEB / safety outcome
```

Simulation-specific measurement logic remains outside the generic ESE
framework. Such use cases act as consumers of the generic experiment
contract.

#### Canonical experiment seed

For every resolved run, `experiment.seed` is the canonical stochastic
realization seed controlled by ESE.

Integrated simulations should use:

```python
config["experiment"]["seed"]
```

as their stochastic seed.

With repetitions, ESE derives deterministic per-repetition seeds from
`experiment.base_seed`. The same repetition seed is reused across
parameter combinations, supporting paired comparisons between factor
settings.

The v0.7 milestone therefore adds:

- recursive result flattening,
- descriptive aggregation of intermediate observations,
- a formal distinction between parameters, intermediate observations,
  and outcome KPIs,
- a canonical ESE-controlled experiment seed,
- regression tests for the extended result contract.

Execution concerns such as graphical viewers, headless operation,
plotting, and simulator-specific evidence generation remain separate
from this semantic result contract.


## Motivation

Individual simulation runs can demonstrate specific system behavior, but they provide only limited evidence about general relationships, influential parameters, interactions, or the robustness of the observed results.

ESE extends ADSim simulations by supporting:

- systematic parameter variation,
- repeated and reproducible simulation runs,
- collection of intermediate and final KPIs,
- statistical analysis of parameter–KPI relationships,
- identification of influential parameters and parameter interactions,
- explainable presentation of observed effects,
- traceability from evaluation results back to experiment configurations and raw simulation outputs.

A representative analysis chain could be:

```text
camera field-of-view occlusion
    → object detection performance
    → AEB activation
    → stopping distance or impact speed
```

The framework is not limited to AEB. It is intended to support different ADSim scenarios, functions, sensors, environmental conditions, impairments, and evaluation questions.

## Objectives

The project aims to provide a reusable experiment layer around ADSim simulations that can:

1. configure simulation experiments independently of the simulation implementation,
2. execute parameter combinations and repetitions reproducibly,
3. collect structured simulation results and KPIs,
4. analyze statistically meaningful relationships,
5. distinguish direct effects, interactions, and random variation,
6. communicate findings in an interpretable and traceable form.

The initial focus is exploratory evaluation and hypothesis generation. Confirmatory statistical testing, formal safety argumentation, and qualification of simulation evidence may be added later where methodologically appropriate.

## Conceptual Position within ADSim

Continuous Integration, Continuous Development, and Explainable Statistical Evaluation may use the same algorithmic simulation interface while serving different purposes.

| Application | Primary purpose | Typical question |
|---|---|---|
| Continuous Integration (CI) | Detect unintended functional or KPI regressions | Did a code change degrade an expected result? |
| Continuous Development (CD) | Support reproducible collaborative development and testing | Can contributors execute and compare the same configured example? |
| Explainable Statistical Evaluation (ESE) | Explore and explain parameter–KPI relationships | Which conditions influence the result, and how? |

The intended common simulation interface is a callable function such as:

```python
result = run_simulation(config)
```

The configuration describes the scenario, system parameters, experiment parameters, and requested outputs. The returned result should contain structured KPIs, relevant intermediate values, execution metadata, and status information.

The final interface will be developed jointly with representative ADSim simulations and should require only limited adaptation of existing examples.

## Scope

### In scope

- YAML-based experiment definitions,
- parameter sweeps and selected experiment designs,
- deterministic and stochastic simulation runs,
- repetitions and controlled random seeds,
- structured collection of KPIs and intermediate signals,
- tabular storage of experiment results,
- descriptive and exploratory statistical evaluation,
- analysis of parameter effects and interactions,
- explainable tables and visualizations,
- reusable adapters for ADSim simulations.

### Initially out of scope

- replacement of the underlying ADSim simulation logic,
- a fixed domain-specific KPI catalogue,
- automated proof of functional safety compliance,
- causal claims without an appropriate experimental design,
- optimization of one specific ADAS function only,
- a stable public API before the first reference implementation has been evaluated.

## Intended Workflow

1. Select an ADSim simulation or example.
2. Expose it through a minimal callable simulation interface.
3. Define experiment parameters, ranges, and constraints.
4. Configure repetitions, seeds, and requested outputs.
5. Execute the experiment reproducibly.
6. Store the configuration, run metadata, intermediate values, and KPIs.
7. Analyze statistical relationships, effects, and interactions.
8. Generate explainable tables, plots, and a concise evaluation report.
9. Use the findings to formulate new hypotheses or refine the experiment design.

## Preliminary Configuration Concept

Experiments should be configurable independently of the underlying simulation implementation, preferably using YAML.

The following example illustrates the intended direction:

```yaml
experiment:
  name: aeb_camera_occlusion
  description: Explore the effect of camera occlusion on AEB performance
  repetitions: 10
  base_seed: 42

simulation:
  entry_point: examples.aeb_example:run_simulation
  timeout_s: 120

parameters:
  camera_occlusion:
    values: [0.0, 0.1, 0.2, 0.3, 0.4]
  initial_speed_mps:
    values: [8.33, 13.89]
  pedestrian_distance_m:
    values: [20.0, 30.0, 40.0]

kpis:
  - pedestrian_detected
  - first_detection_distance_m
  - aeb_triggered
  - brake_trigger_distance_m
  - stopping_distance_m
  - collision_occurred
  - impact_speed_mps

outputs:
  directory: results/aeb_camera_occlusion
  save_run_results: true
  save_intermediate_values: true
```

This structure is preliminary and will be refined during implementation. In particular, parameter constraints, distributions, experiment designs, result schemas, and version metadata still need to be specified.

## Preliminary Simulation Interface

A simulation adapter should accept one resolved run configuration and return a structured result.

```python
from collections.abc import Mapping
from typing import Any


def run_simulation(config: Mapping[str, Any]) -> dict[str, Any]:
    """Execute one configured simulation run and return structured results."""
    ...
```

A preliminary result could contain:

```python
{
    "status": "completed",
    "seed": 42,
    "parameters": {
        "camera_occlusion": 0.2,
        "initial_speed_mps": 13.89,
        "pedestrian_distance_m": 30.0,
    },
    "intermediate": {
        "pedestrian_detected": True,
        "first_detection_distance_m": 22.4,
        "aeb_triggered": True,
        "brake_trigger_distance_m": 17.8,
    },
    "kpis": {
        "stopping_distance_m": 28.6,
        "collision_occurred": False,
        "impact_speed_mps": 0.0,
    },
    "metadata": {
        "simulation_version": "development",
        "execution_time_s": 1.84,
    },
}
```

The separation between parameters, intermediate values, KPIs, and metadata is intended to make the functional chain visible and support explainable evaluation.

## Initial Reference Use Case

The first reference use case should demonstrate the complete ESE workflow with a manageable ADSim example.

A suitable candidate is an AEB simulation with camera impairment:

- **Input parameters:** impairment or occlusion level, initial speed, pedestrian distance, lighting or weather condition, random seed.
- **Intermediate observations:** object detection, confidence, first detection time or distance, AEB decision, brake trigger point.
- **Outcome KPIs:** stopping distance, minimum distance, collision occurrence, impact speed.
- **Evaluation questions:**
  - How strongly does camera impairment affect detection and AEB performance?
  - At which impairment levels do relevant changes become visible?
  - How does initial speed interact with impairment severity?
  - Which intermediate step explains a change in the final KPI?

This use case is intended as a technical demonstrator, not as a complete safety assessment.

## Statistical Evaluation

The initial implementation should begin with transparent and interpretable methods. Depending on data type and experiment design, these may include:

- descriptive statistics and distributions,
- grouped KPI comparisons,
- correlations and rank correlations,
- confidence intervals,
- regression models,
- analysis of main effects and interactions,
- sensitivity measures,
- decision-tree-based exploratory explanations,
- robustness checks across seeds and repetitions.

The selected method must be documented together with its assumptions and limitations. Statistical association must not automatically be interpreted as causation.

## Reproducibility and Traceability

Each experiment should retain sufficient information to reproduce and interpret its results, including where available:

- complete experiment configuration,
- resolved parameter values,
- random seeds,
- simulation and ESE software versions,
- source repository and commit identifier,
- execution timestamp and runtime information,
- status, warnings, and errors,
- raw run results,
- derived datasets,
- analysis configuration and generated outputs.

## Preliminary Repository Structure

The following structure is a starting point and may evolve with the first implementation:

```text
adsim_ese/
├── README.md
├── pyproject.toml
├── configs/
│   └── aeb_camera_occlusion.yaml
├── examples/
│   └── aeb_camera_occlusion.py
├── src/
│   └── adsim_ese/
│       ├── __init__.py
│       ├── config.py
│       ├── experiment.py
│       ├── runner.py
│       ├── results.py
│       └── analysis.py
├── tests/
└── results/
```

The `results/` directory should normally contain generated output and may be excluded from version control except for selected reference results.

## Initial Development Goals

The first development phase will focus on:

- [ ] defining a minimal `run_simulation()` interface,
- [ ] defining a generic result structure,
- [ ] loading and validating experiment definitions from YAML,
- [ ] resolving parameter combinations reproducibly,
- [ ] controlling repetitions and random seeds,
- [ ] executing one simulation adapter,
- [ ] collecting results in a tabular format,
- [ ] recording configuration and software metadata,
- [ ] implementing an initial statistical evaluation,
- [ ] generating first explainable tables and visualizations,
- [ ] demonstrating the complete workflow with one ADSim example.

## Design Principles

- **Reproducibility:** Configurations, seeds, code versions, and analysis steps should be traceable.
- **Modularity:** Experiment definition, execution, storage, analysis, and reporting should remain separable.
- **Explainability:** Results should reveal understandable links between parameters, intermediate behavior, and KPIs.
- **Extensibility:** New simulations, parameters, KPIs, experiment designs, and analysis methods should be easy to add.
- **Compatibility:** Existing ADSim examples should require only limited adaptation.
- **Traceability:** Derived findings should remain linked to configurations and raw simulation outputs.
- **Methodological transparency:** Assumptions, uncertainty, and limitations should be stated explicitly.
- **Incremental development:** Interfaces should be stabilized only after evaluation with representative use cases.

## Open Design Questions

The following questions will guide the initial joint development:

1. What is the smallest useful and sufficiently generic `run_simulation()` interface?
2. Which fields are mandatory in every run result?
3. How should scalar KPIs, time series, events, and artifacts be represented?
4. How should simulations expose configurable parameters without duplicating configuration logic?
5. Which experiment designs should be supported first: full factorial sweeps, one-factor-at-a-time studies, or sampled designs?
6. How should failed, invalid, or timed-out runs be represented and analyzed?
7. Which metadata are required for reproducibility across ADSim repositories?
8. Which statistical methods provide the best balance between explanatory value, robustness, and implementation effort?
9. How can ESE outputs later contribute to structured safety evidence without overstating their validity?

## Contributing

The repository currently serves as a shared development space for refining the ESE concept and implementing the first reference workflow.

Contributions should initially focus on small, reviewable steps. Proposed interface or schema changes should be demonstrated with a concrete use case and documented in the corresponding pull request.

## Contributors

- Prof. Dr. Stefan-Alexander Schneider
- Krisnakumar Mananyanar

## License

The license for this repository has not yet been specified.

## Documentation

[Explainable Statistical Evaluation of Emergency Braking Functions in Scenario-Based Safety Testing](https://github.com/Aakriti-ADAS/adsim_ese/releases/tag/docs-1.0) 

