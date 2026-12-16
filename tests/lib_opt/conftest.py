# doxoade/tests/lib_opt/conftest.py
import shutil
from pathlib import Path
import pytest

@pytest.fixture
def copy_fixture(tmp_path):

    def _copy(src: Path) -> Path:
        dest = tmp_path / src.name
        shutil.copytree(src, dest)
        return dest
    return _copy