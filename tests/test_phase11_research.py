from research.experiments import run_assurance_ablation, run_comparative_experiment


def test_comparative_experiment_is_reproducible_and_synthetic() -> None:
    results = run_comparative_experiment()
    assert [result.name for result in results] == ["direct confidence publication", "full Safety Assurance Engine"]
    assert results[0].data_kind.startswith("synthetic")
    assert results[1].false_positive <= results[0].false_positive


def test_ablation_exposes_safety_tradeoffs() -> None:
    results = run_assurance_ablation()
    full = next(result for result in results if result["name"] == "full")
    without_verification = next(result for result in results if result["name"] == "without verification")
    assert full["false_positive"] == 0
    assert without_verification["false_positive"] > full["false_positive"]
