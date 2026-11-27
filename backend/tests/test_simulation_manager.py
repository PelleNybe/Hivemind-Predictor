import os
import json
import pytest
from app.services.simulation_manager import SimulationManager
from app.services.simulation_manager import SimulationState, SimulationStatus


@pytest.fixture
def temp_sim_manager(tmp_path):
    """Fixture that provides a SimulationManager with a temporary data directory."""
    manager = SimulationManager()
    manager.SIMULATION_DATA_DIR = str(tmp_path / "simulations")
    os.makedirs(manager.SIMULATION_DATA_DIR, exist_ok=True)
    return manager


def test_list_simulations_empty(temp_sim_manager):
    """Test list_simulations when there are no simulations."""
    sims = temp_sim_manager.list_simulations()
    assert len(sims) == 0


def test_list_simulations_with_valid_and_invalid_data(temp_sim_manager):
    """Test list_simulations handles various files/folders correctly."""
    base_dir = temp_sim_manager.SIMULATION_DATA_DIR

    # 1. Valid simulation directory and state
    valid_id_1 = "sim-1"
    os.makedirs(os.path.join(base_dir, valid_id_1))
    state1 = SimulationState(
        simulation_id=valid_id_1,
        project_id="proj-a",
        graph_id="graph-1",
        status=SimulationStatus.CREATED,
    )
    with open(os.path.join(base_dir, valid_id_1, "state.json"), "w") as f:
        json.dump(state1.to_dict(), f)

    # 2. Valid simulation directory, different project
    valid_id_2 = "sim-2"
    os.makedirs(os.path.join(base_dir, valid_id_2))
    state2 = SimulationState(
        simulation_id=valid_id_2,
        project_id="proj-b",
        graph_id="graph-1",
        status=SimulationStatus.CREATED,
    )
    with open(os.path.join(base_dir, valid_id_2, "state.json"), "w") as f:
        json.dump(state2.to_dict(), f)

    # 3. Invalid format: Not a directory
    with open(os.path.join(base_dir, "not-a-dir.txt"), "w") as f:
        f.write("hello")

    # 4. Invalid format: Hidden directory
    os.makedirs(os.path.join(base_dir, ".hidden-sim"))

    # 5. Invalid format: Unsafe ID
    os.makedirs(os.path.join(base_dir, "unsafe..id"))

    # 6. Valid directory but missing/invalid state.json
    valid_id_empty = "sim-empty"
    os.makedirs(os.path.join(base_dir, valid_id_empty))

    # Clear memory cache so it actually reads the directories
    temp_sim_manager._simulations = {}

    # Test listing all
    all_sims = temp_sim_manager.list_simulations()
    assert len(all_sims) == 2
    sim_ids = {s.simulation_id for s in all_sims}
    assert "sim-1" in sim_ids
    assert "sim-2" in sim_ids

    # Test filtering by project_id
    proj_a_sims = temp_sim_manager.list_simulations(project_id="proj-a")
    assert len(proj_a_sims) == 1
    assert proj_a_sims[0].simulation_id == "sim-1"

    proj_b_sims = temp_sim_manager.list_simulations(project_id="proj-b")
    assert len(proj_b_sims) == 1
    assert proj_b_sims[0].simulation_id == "sim-2"

    proj_c_sims = temp_sim_manager.list_simulations(project_id="proj-c")
    assert len(proj_c_sims) == 0


def test_list_simulations_cached(temp_sim_manager):
    """Test list_simulations when some are cached in memory."""
    base_dir = temp_sim_manager.SIMULATION_DATA_DIR

    # Create valid directory but no valid file
    valid_id_1 = "sim-1"
    os.makedirs(os.path.join(base_dir, valid_id_1))

    # Inject directly into cache to ensure cache reading works
    state1 = SimulationState(
        simulation_id=valid_id_1,
        project_id="proj-a",
        graph_id="graph-1",
        status=SimulationStatus.CREATED,
    )
    temp_sim_manager._simulations[valid_id_1] = state1

    sims = temp_sim_manager.list_simulations()
    assert len(sims) == 1
    assert sims[0].simulation_id == "sim-1"
