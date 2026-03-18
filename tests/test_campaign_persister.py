"""Tests for campaign persister.

Tests verify:
- persist_pipeline_data correctly wires validated data
- Film Noir title fallback in chain linking
- Prerequisite resolution uses validated data
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import MagicMock

from tests.conftest import make_mission_item
from unfamiliar.campaign.persister import (
    _persist_category_chains,
)
from unfamiliar.constants import InvestigationCategory
from unfamiliar.llm.missions.schemas import ChainResponse, MissionItemResponse

if TYPE_CHECKING:
    from unfamiliar.models.mission import ChainMissionLink


def make_mission_response(
    title: str,
    title_plain: str,
    prerequisite_titles: list[str] | None = None,
) -> MissionItemResponse:
    """Create a mission response with both title and title_plain."""
    return make_mission_item(
        title=title,
        title_plain=title_plain,
        prerequisite_titles=prerequisite_titles or [],
    )


class TestPersistCategoryChainsFilmNoirFallback:
    """Tests for Film Noir title fallback in _persist_category_chains."""

    def test_film_noir_title_fallback_creates_link(self):
        """Chain using Film Noir title creates link via fallback lookup."""
        db = MagicMock()
        campaign_id = 1
        category = InvestigationCategory.ARCHITECTURE
        warnings: list[str] = []

        # Mission with different Film Noir and title_plain
        mission = make_mission_response(
            title="The Factory Floor",
            title_plain="Understand Factory Pattern",
        )

        # Mission ID map keyed on title_plain
        mission_id_map = {"Understand Factory Pattern": 42}

        # Chain uses Film Noir title
        chain = ChainResponse(
            name="Learning Path",
            name_plain="Learning Path",
            description="A learning path",
            mission_titles=["The Factory Floor"],  # Film Noir title
        )

        # Mock chain repo
        mock_chain_repo = MagicMock()
        mock_chain = MagicMock()
        mock_chain.id = 100
        mock_chain_repo.create.return_value = mock_chain
        db.chain_repo = mock_chain_repo

        # Track add_missions calls
        captured_links: list[ChainMissionLink] = []

        def capture_links(chain_id, links):
            captured_links.extend(links)

        mock_chain_repo.add_missions.side_effect = capture_links

        result = _persist_category_chains(
            db=db,
            campaign_id=campaign_id,
            category=category,
            chains=[chain],
            mission_id_map=mission_id_map,
            warnings=warnings,
            missions=[mission],
        )

        # Should have created the chain
        assert result == 1
        # Should have linked to mission ID 42 via fallback
        assert len(captured_links) == 1
        assert captured_links[0].mission_id == 42
        # Should have a warning about the fallback
        assert any("fallback" in w.lower() for w in warnings)

    def test_title_plain_match_no_fallback_needed(self):
        """Chain using title_plain creates link directly, no fallback warning."""
        db = MagicMock()
        campaign_id = 1
        category = InvestigationCategory.ARCHITECTURE
        warnings: list[str] = []

        mission = make_mission_response(
            title="Film Noir Title",
            title_plain="Plain Title",
        )

        mission_id_map = {"Plain Title": 42}

        # Chain uses title_plain directly
        chain = ChainResponse(
            name="Direct Chain",
            name_plain="Direct Chain",
            description="Direct lookup",
            mission_titles=["Plain Title"],  # Already title_plain
        )

        mock_chain_repo = MagicMock()
        mock_chain = MagicMock()
        mock_chain.id = 100
        mock_chain_repo.create.return_value = mock_chain
        db.chain_repo = mock_chain_repo

        captured_links: list[ChainMissionLink] = []

        def capture_links(chain_id, links):
            captured_links.extend(links)

        mock_chain_repo.add_missions.side_effect = capture_links

        result = _persist_category_chains(
            db=db,
            campaign_id=campaign_id,
            category=category,
            chains=[chain],
            mission_id_map=mission_id_map,
            warnings=warnings,
            missions=[mission],
        )

        assert result == 1
        assert len(captured_links) == 1
        assert captured_links[0].mission_id == 42
        # No fallback warning when title_plain match works
        assert not any("fallback" in w.lower() for w in warnings)

    def test_unknown_title_creates_warning_skips_link(self):
        """Unknown title (not in title_plain or Film Noir) creates
        warning, skips link.
        """
        db = MagicMock()
        campaign_id = 1
        category = InvestigationCategory.ARCHITECTURE
        warnings: list[str] = []

        mission = make_mission_response(
            title="Known Film Noir",
            title_plain="Known Plain",
        )

        mission_id_map = {"Known Plain": 42}

        # Chain uses completely unknown title
        chain = ChainResponse(
            name="Bad Chain",
            name_plain="Bad Chain",
            description="Unknown mission",
            mission_titles=["Totally Unknown Title"],
        )

        mock_chain_repo = MagicMock()
        mock_chain = MagicMock()
        mock_chain.id = 100
        mock_chain_repo.create.return_value = mock_chain
        db.chain_repo = mock_chain_repo

        captured_links: list[ChainMissionLink] = []

        def capture_links(chain_id, links):
            captured_links.extend(links)

        mock_chain_repo.add_missions.side_effect = capture_links

        result = _persist_category_chains(
            db=db,
            campaign_id=campaign_id,
            category=category,
            chains=[chain],
            mission_id_map=mission_id_map,
            warnings=warnings,
            missions=[mission],
        )

        assert result == 1  # Chain still created
        assert len(captured_links) == 0  # No links added
        assert any("unknown" in w.lower() for w in warnings)

    def test_no_missions_provided_no_fallback(self):
        """When missions=None, fallback is not used (backwards compatible)."""
        db = MagicMock()
        campaign_id = 1
        category = InvestigationCategory.ARCHITECTURE
        warnings: list[str] = []

        mission_id_map = {"Known Plain": 42}

        # Chain uses Film Noir title
        chain = ChainResponse(
            name="No Fallback Chain",
            name_plain="No Fallback Chain",
            description="No missions provided",
            mission_titles=["Some Film Noir Title"],
        )

        mock_chain_repo = MagicMock()
        mock_chain = MagicMock()
        mock_chain.id = 100
        mock_chain_repo.create.return_value = mock_chain
        db.chain_repo = mock_chain_repo

        captured_links: list[ChainMissionLink] = []

        def capture_links(chain_id, links):
            captured_links.extend(links)

        mock_chain_repo.add_missions.side_effect = capture_links

        result = _persist_category_chains(
            db=db,
            campaign_id=campaign_id,
            category=category,
            chains=[chain],
            mission_id_map=mission_id_map,
            warnings=warnings,
            missions=None,  # No missions provided
        )

        assert result == 1
        # Without missions, fallback can't work - link should be skipped
        assert len(captured_links) == 0
        assert any("unknown" in w.lower() for w in warnings)


class TestResolveAllPrerequisites:
    """Tests for _resolve_all_prerequisites using validated data."""

    def test_uses_validated_prerequisites_skips_removed_bad_prereq(self):
        """Prerequisite resolution uses validated data - removed bad
        prereqs are skipped.
        """
        from unfamiliar.campaign.persister import _resolve_all_prerequisites
        from unfamiliar.llm.missions.pipeline import PipelineResult
        from unfamiliar.llm.missions.schemas import CategoryMissionsResponse

        db = MagicMock()
        warnings: list[str] = []

        # Create two missions - one root, one dependent
        # The dependent mission had a bad prerequisite that was REMOVED by validation
        root_mission = make_mission_response(
            title="The Beginning",
            title_plain="Start Here",
        )
        # Simulating post-validation state: prereq "Nonexistent Mission" was removed
        dependent_mission = make_mission_response(
            title="The Next Step",
            title_plain="Continue Learning",
        )
        dependent_mission.prerequisite_titles = ["Start Here"]  # Valid, kept prereq

        # Build pipeline result with validated missions
        category_response = CategoryMissionsResponse(
            missions=[root_mission, dependent_mission],
            chains=[],
        )

        pipeline_result = PipelineResult()
        pipeline_result.category_missions["architecture"] = category_response
        pipeline_result.completed_categories = ["architecture"]

        # Mission ID map (simulating what _persist_category_missions would return)
        category_mission_lookup = {
            "architecture": {
                "Start Here": 1,
                "Continue Learning": 2,
            }
        }

        # Track add_prerequisites calls
        captured_prereqs: list[tuple[int, list[int]]] = []

        def capture_prereqs(mission_id, prereq_ids):
            captured_prereqs.append((mission_id, prereq_ids))

        db.mission_file_ref_repo.add_prerequisites.side_effect = capture_prereqs

        _resolve_all_prerequisites(
            db=db,
            pipeline_result=pipeline_result,
            category_mission_lookup=category_mission_lookup,
            warnings=warnings,
        )

        # Should have created prereq link for mission 2 -> mission 1
        assert len(captured_prereqs) == 1
        assert captured_prereqs[0][0] == 2  # dependent mission ID
        assert captured_prereqs[0][1] == [1]  # prereq mission ID
        # No warning about missing prereq because validation already cleaned it
        assert not any("unknown" in w.lower() for w in warnings)

    def test_reports_unknown_prereq_if_not_in_lookup(self):
        """Prerequisite not in mission_id_map is reported as unknown."""
        from unfamiliar.campaign.persister import _resolve_all_prerequisites
        from unfamiliar.llm.missions.pipeline import PipelineResult
        from unfamiliar.llm.missions.schemas import CategoryMissionsResponse

        db = MagicMock()
        warnings: list[str] = []

        # Mission with a prereq that doesn't exist in the lookup
        mission = make_mission_response(
            title="Orphan Mission",
            title_plain="Orphan Mission",
        )
        mission.prerequisite_titles = ["Missing Parent"]

        category_response = CategoryMissionsResponse(
            missions=[mission],
            chains=[],
        )

        pipeline_result = PipelineResult()
        pipeline_result.category_missions["architecture"] = category_response
        pipeline_result.completed_categories = ["architecture"]

        # Mission ID map without the prereq
        category_mission_lookup = {
            "architecture": {
                "Orphan Mission": 1,
                # "Missing Parent" intentionally not in lookup
            }
        }

        _resolve_all_prerequisites(
            db=db,
            pipeline_result=pipeline_result,
            category_mission_lookup=category_mission_lookup,
            warnings=warnings,
        )
        # Should have a warning about unknown prerequisite
        assert any(
            "unknown" in w.lower() and "missing parent" in w.lower() for w in warnings
        )
        # Should NOT have called add_prerequisites
        db.mission_file_ref_repo.add_prerequisites.assert_not_called()
