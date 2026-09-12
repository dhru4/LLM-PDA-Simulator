from pathlib import Path
import shutil


DATA_ROOT = Path.home() / "LLM_PDA_Simulator_Data"
SCENARIO_DIR = DATA_ROOT / "scenarios"
CONDITION_DIR = DATA_ROOT / "conditions"
LOG_DIR = DATA_ROOT / "logs"
CONFIG_DIR = DATA_ROOT / "configs"
DIAGNOSTIC_DIR = DATA_ROOT / "diagnostics"
EXPERIMENT_DIR = DATA_ROOT / "experiments"
HMI_DIR = DATA_ROOT / "hmi"


def ensure_data_directories():
    for path in (
        DATA_ROOT,
        SCENARIO_DIR,
        CONDITION_DIR,
        LOG_DIR,
        CONFIG_DIR,
        DIAGNOSTIC_DIR,
        EXPERIMENT_DIR,
        HMI_DIR,
    ):
        path.mkdir(parents=True, exist_ok=True)


def _install_examples(extension_root: Path, source_folder: str, target_dir: Path):
    ensure_data_directories()
    examples_dir = extension_root / source_folder
    installed = []
    if not examples_dir.exists():
        return installed
    for source in examples_dir.glob("*.json"):
        target = target_dir / source.name
        if not target.exists():
            shutil.copy2(source, target)
            installed.append(target)
    return installed


def install_example_scenarios(extension_root: Path):
    """Copy bundled scenarios only when a same-named user file does not exist."""
    return _install_examples(extension_root, "examples", SCENARIO_DIR)


def install_example_conditions(extension_root: Path):
    """Copy bundled conditions without overwriting researcher-edited files."""
    return _install_examples(extension_root, "conditions", CONDITION_DIR)
