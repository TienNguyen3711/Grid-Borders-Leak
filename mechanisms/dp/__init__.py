"""SQ3: wrappers around released DP trajectory mechanisms (code in external/, commits in configs/mechanisms.yaml).

Every wrapper exposes run(dataset, epsilon, seed) -> list of synthetic trajectories (numpy arrays of x, y in km),
the interface of audit.harness.
"""
