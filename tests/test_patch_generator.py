import pytest
from unittest.mock import patch, MagicMock
from backend.modules.patch_generator import PatchGenerator

def test_validate_syntax():
    valid_code = "import pandas as pd\ndf = pd.DataFrame()"
    invalid_code = "import pandas as pd\ndef foo("
    assert PatchGenerator.validate_syntax(valid_code) is True
    assert PatchGenerator.validate_syntax(invalid_code) is False
    assert PatchGenerator.validate_syntax("") is False

def test_compute_confidence():
    orig = "df.append(record)"
    patched = "pd.concat([df, record])"
    
    score_valid = PatchGenerator.compute_confidence(orig, patched, syntax_valid=True, method="rule_based")
    assert score_valid >= 0.8

    score_invalid = PatchGenerator.compute_confidence(orig, patched, syntax_valid=False, method="rule_based")
    assert score_invalid == 0.1

def test_build_prompt():
    generator = PatchGenerator()
    loc = {
        "file_path": "main.py",
        "line_number": 10,
        "code_snippet": "df.append(rec)",
        "enclosing_function": "add_row"
    }
    bc = {
        "old_api": "df.append(other)",
        "new_api": "pd.concat([df, other])",
        "description": "DataFrame.append removed"
    }
    prompt = generator.build_prompt(loc, bc)
    assert "DataFrame.append removed" in prompt
    assert "df.append(other)" in prompt
    assert "main.py:10" in prompt

def test_generate_patch_rule_fallback():
    generator = PatchGenerator()
    loc = {
        "file_path": "main.py",
        "line_number": 5,
        "code_snippet": "return df.append(record)",
        "enclosing_function": "add_record"
    }
    bc = {
        "old_api": "df.append(other)",
        "new_api": "pd.concat([df, other])",
        "description": "DataFrame.append removed",
        "correct_fix": "return pd.concat([df, record])"
    }
    patch_res = generator.generate_patch(loc, bc)
    assert patch_res["syntax_valid"] is True
    assert patch_res["status"] == "validated"
    assert "pd.concat" in patch_res["patched_code"]
    assert patch_res["confidence_score"] > 0.7

def test_generate_patch_claude_ai():
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.content = [
        MagicMock(text='{"patched_code": "return pd.concat([df, rec])", "explanation": "Used pd.concat instead of append"}')
    ]
    mock_client.messages.create.return_value = mock_response

    generator = PatchGenerator()
    generator._client = mock_client

    loc = {"file_path": "test.py", "line_number": 1, "code_snippet": "df.append(rec)"}
    bc = {"old_api": "df.append", "new_api": "pd.concat", "description": "append removed"}

    patch_res = generator.generate_patch(loc, bc)
    assert patch_res["syntax_valid"] is True
    assert patch_res["method"] == "claude_ai"
    assert "pd.concat" in patch_res["patched_code"]
    assert patch_res["explanation"] == "Used pd.concat instead of append"
