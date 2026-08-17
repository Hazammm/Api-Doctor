import pytest
import tempfile
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.database import Base

@pytest.fixture
def db_session():
    """Create an in-memory SQLite session for testing."""
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()

@pytest.fixture
def sample_repo_dir():
    """Create a temporary directory with mock dependency files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # requirements.txt
        req_file = tmp_path / "requirements.txt"
        req_file.write_text("pandas==1.5.3\nrequests>=2.28.0\n# comment\n", encoding="utf-8")
        
        # pyproject.toml
        toml_file = tmp_path / "pyproject.toml"
        toml_file.write_text('[project]\ndependencies = ["flask==2.2.0", "numpy>=1.24.0"]\n', encoding="utf-8")
        
        # setup.cfg
        cfg_file = tmp_path / "setup.cfg"
        cfg_file.write_text('[options]\ninstall_requires =\n    django>=4.0\n', encoding="utf-8")
        
        # setup.py
        setup_file = tmp_path / "setup.py"
        setup_file.write_text('from setuptools import setup\nsetup(name="test", install_requires=["sqlalchemy==1.4.0"])\n', encoding="utf-8")

        # sample python file with old API call
        py_file = tmp_path / "main.py"
        py_file.write_text('import pandas as pd\n\ndef run():\n    df1 = pd.DataFrame()\n    df2 = pd.DataFrame()\n    return df1.append(df2)\n', encoding="utf-8")
        
        yield str(tmp_path)
