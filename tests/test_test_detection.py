"""Tests for test file detection and coverage parsing.

Tests detect_tests and _is_test_file from analysis/testing.py.
Pure function tests with zero IO (coverage XML uses tmp_path).
All fields asserted. Exact count assertions.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from xml.etree.ElementTree import ParseError

import pytest

from tests.conftest import make_file_info, make_parsed_file
from unfamiliar.analysis.models import ParsedFile, ParsedImport
from unfamiliar.analysis.testing import (
    _is_test_file,
    _parse_coverage_xml,
    detect_tests,
)

if TYPE_CHECKING:
    from pathlib import Path


class TestIsTestFile:
    """Tests for _is_test_file helper function."""

    def test_tests_directory_returns_true(self):
        """File in tests/ directory is a test file."""
        assert _is_test_file("tests/utils.py") is True

    def test_test_prefix_returns_true(self):
        """File with test_ prefix is a test file."""
        assert _is_test_file("test_scoring.py") is True

    def test_test_suffix_returns_true(self):
        """File with _test suffix is a test file."""
        assert _is_test_file("utils_test.py") is True

    def test_spec_ts_returns_true(self):
        """TypeScript .spec.ts file is a test file."""
        assert _is_test_file("component.spec.ts") is True

    def test_spec_js_returns_true(self):
        """JavaScript .spec.js file is a test file."""
        assert _is_test_file("component.spec.js") is True

    def test_test_ts_returns_true(self):
        """TypeScript .test.ts file is a test file."""
        assert _is_test_file("component.test.ts") is True

    def test_test_js_returns_true(self):
        """JavaScript .test.js file is a test file."""
        assert _is_test_file("component.test.js") is True

    def test___tests___directory_returns_true(self):
        """File in __tests__/ directory is a test file."""
        assert _is_test_file("__tests__/utils.js") is True

    def test_spec_directory_returns_true(self):
        """File in spec/ directory is a test file."""
        assert _is_test_file("spec/api_spec.rb") is True

    def test_regular_file_returns_false(self):
        """Regular source file is not a test file."""
        assert _is_test_file("src/main.py") is False

    def test_setup_py_returns_false(self):
        """setup.py is not a test file."""
        assert _is_test_file("setup.py") is False

    def test_init_py_returns_false(self):
        """__init__.py is not a test file."""
        assert _is_test_file("__init__.py") is False

    def test_pyproject_toml_returns_false(self):
        """pyproject.toml is not a test file."""
        assert _is_test_file("pyproject.toml") is False


class TestDetectTests:
    """Tests for detect_tests function."""

    def test_no_test_files_empty_test_files_set(self, tmp_path: Path):
        """Repository with no test files has empty test_files set."""
        files = [
            make_file_info("src/main.py"),
            make_file_info("src/utils.py"),
        ]
        parsed = {f.path: make_parsed_file(f.path) for f in files}

        result = detect_tests(files, parsed, tmp_path)

        assert result.test_files == set()

    def test_no_test_files_all_in_untested(self, tmp_path: Path):
        """All non-test files appear in untested_files."""
        files = [
            make_file_info("src/main.py"),
            make_file_info("src/utils.py"),
        ]
        parsed = {f.path: make_parsed_file(f.path) for f in files}

        result = detect_tests(files, parsed, tmp_path)

        assert result.untested_files == {"src/main.py", "src/utils.py"}

    def test_no_coverage_tier_is_basic(self, tmp_path: Path):
        """Without coverage.xml, tier is 'basic'."""
        files = [make_file_info("src/main.py")]
        parsed = {f.path: make_parsed_file(f.path) for f in files}

        result = detect_tests(files, parsed, tmp_path)

        assert result.tier == "basic"

    def test_test_file_detected_by_convention(self, tmp_path: Path):
        """Test files are detected by naming convention."""
        files = [
            make_file_info("src/main.py"),
            make_file_info("tests/test_main.py"),
        ]
        parsed = {f.path: make_parsed_file(f.path) for f in files}

        result = detect_tests(files, parsed, tmp_path)

        assert len(result.test_files) == 1
        assert "tests/test_main.py" in result.test_files

    def test_source_to_tests_mapping(self, tmp_path: Path):
        """source_to_tests maps a source file to the test file that imports it.

        Uses an absolute import 'main' from tests/test_main.py, which
        _find_source_for_import resolves to main.py in the file list.
        """
        files = [
            make_file_info("main.py"),
            make_file_info("tests/test_main.py"),
        ]
        parsed = {
            "main.py": make_parsed_file("main.py"),
            "tests/test_main.py": ParsedFile(
                path="tests/test_main.py",
                language="python",
                imports=[
                    ParsedImport(
                        source_path="tests/test_main.py",
                        target="main",
                        is_relative=False,
                        names=["main"],
                    )
                ],
                definitions=[],
                entry_points=[],
                complexity=0,
                line_count=10,
            ),
        }

        result = detect_tests(files, parsed, tmp_path)

        assert result.source_to_tests == {"main.py": ["tests/test_main.py"]}

    def test_test_files_not_in_untested(self, tmp_path: Path):
        """Test files are excluded from untested_files."""
        files = [
            make_file_info("src/main.py"),
            make_file_info("tests/test_main.py"),
        ]
        parsed = {f.path: make_parsed_file(f.path) for f in files}

        result = detect_tests(files, parsed, tmp_path)

        assert "tests/test_main.py" not in result.untested_files

    def test_coverage_xml_sets_enhanced_tier(self, tmp_path: Path):
        """With coverage.xml, tier is 'enhanced'."""
        files = [
            make_file_info("src/main.py"),
            make_file_info("src/utils.py"),
        ]
        parsed = {f.path: make_parsed_file(f.path) for f in files}

        xml_content = """<?xml version="1.0"?>
<coverage>
  <packages>
    <package>
      <classes>
        <class filename="src/main.py" line-rate="0.75"/>
        <class filename="src/utils.py" line-rate="0.50"/>
      </classes>
    </package>
  </packages>
</coverage>
"""
        (tmp_path / "coverage.xml").write_text(xml_content)

        result = detect_tests(files, parsed, tmp_path)

        assert result.tier == "enhanced"
        assert result.coverage_summary == {"src/main.py": 0.75, "src/utils.py": 0.50}


class TestParseCoverageXml:
    """Tests for _parse_coverage_xml helper function."""

    def test_valid_xml_returns_coverage_dict(self, tmp_path: Path):
        """Valid Cobertura XML returns coverage percentages."""
        xml_content = """<?xml version="1.0"?>
<coverage>
  <packages>
    <package>
      <classes>
        <class filename="src/main.py" line-rate="0.75"/>
        <class filename="src/utils.py" line-rate="0.50"/>
      </classes>
    </package>
  </packages>
</coverage>
"""
        coverage_path = tmp_path / "coverage.xml"
        coverage_path.write_text(xml_content)

        result = _parse_coverage_xml(coverage_path)

        assert len(result) == 2
        assert result["src/main.py"] == 0.75
        assert result["src/utils.py"] == 0.50

    def test_normalized_filename_strips_dot_slash(self, tmp_path: Path):
        """Filenames with ./ prefix are normalized."""
        xml_content = """<?xml version="1.0"?>
<coverage>
  <packages>
    <package>
      <classes>
        <class filename="./src/main.py" line-rate="1.0"/>
      </classes>
    </package>
  </packages>
</coverage>
"""
        coverage_path = tmp_path / "coverage.xml"
        coverage_path.write_text(xml_content)

        result = _parse_coverage_xml(coverage_path)

        assert "src/main.py" in result
        assert result["src/main.py"] == 1.0

    def test_empty_xml_returns_empty_dict(self, tmp_path: Path):
        """Empty/minimal XML returns empty dict."""
        xml_content = """<?xml version="1.0"?>
<coverage>
  <packages>
  </packages>
</coverage>
"""
        coverage_path = tmp_path / "coverage.xml"
        coverage_path.write_text(xml_content)

        result = _parse_coverage_xml(coverage_path)

        assert result == {}

    def test_invalid_xml_raises_parse_error(self, tmp_path: Path):
        """Malformed XML raises ET.ParseError."""
        coverage_path = tmp_path / "coverage.xml"
        coverage_path.write_text("not valid xml <")

        with pytest.raises(ParseError):  # ET.ParseError or similar
            _parse_coverage_xml(coverage_path)

    def test_file_with_zero_coverage(self, tmp_path: Path):
        """File with 0% coverage is included in results."""
        xml_content = """<?xml version="1.0"?>
<coverage>
  <packages>
    <package>
      <classes>
        <class filename="src/untested.py" line-rate="0.0"/>
      </classes>
    </package>
  </packages>
</coverage>
"""
        coverage_path = tmp_path / "coverage.xml"
        coverage_path.write_text(xml_content)

        result = _parse_coverage_xml(coverage_path)

        assert result["src/untested.py"] == 0.0


class TestAllFieldsAsserted:
    """Tests ensuring all TestInfo fields are asserted."""

    def test_all_testinfo_fields_populated(self, tmp_path: Path):
        """detect_tests returns TestInfo with all fields populated."""
        files = [
            make_file_info("src/main.py"),
            make_file_info("tests/test_main.py"),
        ]
        parsed = {f.path: make_parsed_file(f.path) for f in files}

        result = detect_tests(files, parsed, tmp_path)

        # All fields should be present and of correct type
        assert isinstance(result.test_files, set)
        assert isinstance(result.source_to_tests, dict)
        assert isinstance(result.untested_files, set)
        assert result.tier in ("basic", "enhanced")
        assert isinstance(result.coverage_summary, dict)
