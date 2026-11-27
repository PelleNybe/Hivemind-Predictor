from app.api.simulation import optimize_interview_prompt, INTERVIEW_PROMPT_PREFIX


def test_optimize_interview_prompt_empty():
    assert optimize_interview_prompt("") == ""
    assert optimize_interview_prompt(None) is None


def test_optimize_interview_prompt_normal():
    prompt = "What is your name?"
    expected = f"{INTERVIEW_PROMPT_PREFIX}{prompt}"
    assert optimize_interview_prompt(prompt) == expected


def test_optimize_interview_prompt_already_prefixed():
    prompt = f"{INTERVIEW_PROMPT_PREFIX}What is your name?"
    assert optimize_interview_prompt(prompt) == prompt


def test_fix_truncated_json():
    from app.services.simulation_config_generator import SimulationConfigGenerator

    # We can mock the required dependencies since we only need to test a pure method
    generator = SimulationConfigGenerator(
        api_key="test", base_url="test", model_name="test"
    )

    cases = [
        ('{"a": "b", "c', '{"a": "b", "c":null}'),
        ('{"a": "b", "c"', '{"a": "b", "c":null}'),
        ('{"a": 1, "b": ', '{"a": 1, "b":null}'),
        ('{"a": 1, "b": [', '{"a": 1, "b": []}'),
        ('{"a": 1, "b": {', '{"a": 1, "b": {}}'),
        ('{"a": ', '{"a":null}'),
        ('{"a": 1, "b": true', '{"a": 1, "b": true}'),
        ('{"a": 1, "b": null', '{"a": 1, "b": null}'),
        ('{"a": 1, "b": "str', '{"a": 1, "b": "str"}'),
        ('{"a": [1, 2', '{"a": [1, 2]}'),
        ('[{"a": 1}, {"b": 2', '[{"a": 1}, {"b": 2}]'),
        ('{"a": {"b": 1', '{"a": {"b": 1}}'),
        ('{"a": "b", "c": ', '{"a": "b", "c":null}'),
        ('{"a": "b", "c": "d', '{"a": "b", "c": "d"}'),
        ('{"a": "b", "c": ["d', '{"a": "b", "c": ["d"]}'),
        ("[", "[]"),
        ("{", "{}"),
        ('{"a": 1,', '{"a": 1}'),
        ('{"a": 123.', '{"a":null}'),
        ('{"a": "b", "c": tr', '{"a": "b", "c":null}'),
        ('{"a": "b", "c": fa', '{"a": "b", "c":null}'),
        ('{"a": "b", "c": nu', '{"a": "b", "c":null}'),
        ('{"a": "b", "c": t', '{"a": "b", "c":null}'),
        ('{"a": [tr', '{"a": [null]}'),
        ('{"a": [1, fa', '{"a": [1,null]}'),
        ('{"a": [1, 12.', '{"a": [1,null]}'),
    ]

    for original, expected in cases:
        fixed = generator._fix_truncated_json(original)
        assert fixed == expected
        # Should not raise exception
        import json

        json.loads(fixed)
