"""Tests for Phase 20 functions: reopen_campaign, CampaignExistsError, decorations
 icons, dedup.

This file tests the new functions and types introduced in Phase 20
 (Polish and Deferrals).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from unfamiliar.campaign.missions import (
    MissionStatusError,
    reopen_campaign,
)
from unfamiliar.constants import (
    CampaignStatus,
    InvestigationCategory,
    MissionDifficulty,
    MissionStatus,
)
from unfamiliar.db import open_campaign_db
from unfamiliar.models import Campaign, Mission
from unfamiliar.tui.themes import get_theme


class TestReopenCampaign:
    """Tests for reopen_campaign function."""

    def test_closed_campaign_reopens_to_active(self, tmp_path: Path):
        """CLOSED campaign successfully reopens to ACTIVE."""
        db = open_campaign_db(tmp_path)

        # Create a closed campaign
        campaign = db.campaign_repo.create(
            Campaign(
                repo_path=str(tmp_path),
                status=CampaignStatus.CLOSED,
            )
        )

        # Reopen it
        reopen_campaign(db, campaign.id)

        # Verify status is now ACTIVE
        result = db.campaign_repo.get(campaign.id)
        assert result is not None
        assert result.status == CampaignStatus.ACTIVE

    def test_active_campaign_raises_error(self, tmp_path: Path):
        """ACTIVE campaign cannot be reopened."""
        db = open_campaign_db(tmp_path)

        campaign = db.campaign_repo.create(
            Campaign(
                repo_path=str(tmp_path),
                status=CampaignStatus.ACTIVE,
            )
        )

        with pytest.raises(MissionStatusError) as exc_info:
            reopen_campaign(db, campaign.id)

        assert "not CLOSED" in str(exc_info.value)
        assert exc_info.value.mission_id == campaign.id

    def test_initializing_campaign_raises_error(self, tmp_path: Path):
        """INITIALIZING campaign cannot be reopened."""
        db = open_campaign_db(tmp_path)

        campaign = db.campaign_repo.create(
            Campaign(
                repo_path=str(tmp_path),
                status=CampaignStatus.INITIALIZING,
            )
        )

        with pytest.raises(MissionStatusError) as exc_info:
            reopen_campaign(db, campaign.id)

        assert "not CLOSED" in str(exc_info.value)

    def test_nonexistent_campaign_raises_error(self, tmp_path: Path):
        """Nonexistent campaign ID raises error."""
        db = open_campaign_db(tmp_path)

        with pytest.raises(MissionStatusError) as exc_info:
            reopen_campaign(db, 99999)

        assert "not found" in str(exc_info.value)


class TestCampaignExistsError:
    """Tests for CampaignExistsError exception."""

    def test_error_message_includes_progress(self, tmp_path: Path):
        """CampaignExistsError message includes completed/total counts."""
        from unfamiliar.campaign.types import CampaignExistsError

        error = CampaignExistsError(
            campaign_dir=Path("/fake/campaign-dir"),
            completed_count=5,
            total_count=10,
        )

        msg = str(error)
        assert "5/10" in msg
        assert "campaign-dir" in msg
        assert "--force" in msg

    def test_error_attributes_accessible(self, tmp_path: Path):
        """CampaignExistsError exposes attributes for CLI use."""
        from unfamiliar.campaign.types import CampaignExistsError

        error = CampaignExistsError(
            campaign_dir=Path("/fake/path"),
            completed_count=3,
            total_count=7,
        )

        assert error.campaign_dir == Path("/fake/path")
        assert error.completed_count == 3
        assert error.total_count == 7


class TestThemeConfigIcons:
    """Tests for ThemeConfig.icon() method."""

    def test_known_icon_returns_value(self):
        """Known icon key returns configured value."""
        theme = get_theme("film_noir")

        assert theme.icon("available") == "○"
        assert theme.icon("completed") == "●"
        assert theme.icon("locked") == "🔒"
        assert theme.icon("in_progress") == "◈"

    def test_unknown_icon_returns_key(self):
        """Unknown icon key returns the key itself as fallback."""
        theme = get_theme("film_noir")

        assert theme.icon("nonexistent") == "nonexistent"

    def test_all_film_noir_icons_present(self):
        """All expected icon keys are present in Film Noir theme."""
        theme = get_theme("film_noir")

        expected_keys = [
            "available",
            "completed",
            "locked",
            "in_progress",
            "warning",
            "error",
        ]

        for key in expected_keys:
            assert key in theme.icons, f"Missing icon key: {key}"
            assert len(theme.icons[key]) > 0, f"Icon {key} is empty"


class TestThemeConfigDecoration:
    """Tests for ThemeConfig.decoration() method."""

    def test_known_decoration_returns_value(self):
        """Known decoration key returns configured value."""
        theme = get_theme("film_noir")

        divider = theme.decoration("divider")
        assert "✦" in divider

    def test_unknown_decoration_returns_key(self):
        """Unknown decoration key returns the key itself as fallback."""
        theme = get_theme("film_noir")

        assert theme.decoration("nonexistent") == "nonexistent"

    def test_all_film_noir_decorations_present(self):
        """All expected decoration keys are present in Film Noir theme."""
        theme = get_theme("film_noir")

        expected_keys = [
            "divider",
            "divider_heavy",
            "bullet",
            "section_separator",
        ]

        for key in expected_keys:
            assert key in theme.decorations, f"Missing decoration key: {key}"
            assert len(theme.decorations[key]) > 0, f"Decoration {key} is empty"


class TestMissionCountMethods:
    """Tests for mission repository count methods."""

    def test_count_by_campaign_returns_total(self, tmp_path: Path):
        """count_by_campaign returns total mission count."""
        db = open_campaign_db(tmp_path)

        # Create campaign
        campaign = db.campaign_repo.create(
            Campaign(
                repo_path=str(tmp_path),
                status=CampaignStatus.ACTIVE,
            )
        )

        # Initially no missions
        assert db.mission_repo.count_by_campaign(campaign.id) == 0

        # Add some missions
        for i in range(3):
            db.mission_repo.create(
                Mission(
                    campaign_id=campaign.id,
                    title=f"Mission {i}",
                    title_plain=f"Mission {i}",
                    description="Test",
                    category=InvestigationCategory.ARCHITECTURE,
                    difficulty=MissionDifficulty.QUICK,
                    status=MissionStatus.AVAILABLE,
                    time_estimate_minutes=5,
                    completion_condition="Complete the test",
                )
            )

        assert db.mission_repo.count_by_campaign(campaign.id) == 3

    def test_count_completed_returns_zero_initially(self, tmp_path: Path):
        """count_completed returns 0 when no missions completed."""
        db = open_campaign_db(tmp_path)

        campaign = db.campaign_repo.create(
            Campaign(
                repo_path=str(tmp_path),
                status=CampaignStatus.ACTIVE,
            )
        )

        assert db.mission_repo.count_completed(campaign.id) == 0

    def test_count_completed_increments(self, tmp_path: Path):
        """count_completed returns correct count after completions."""
        db = open_campaign_db(tmp_path)

        campaign = db.campaign_repo.create(
            Campaign(
                repo_path=str(tmp_path),
                status=CampaignStatus.ACTIVE,
            )
        )

        # Create and complete missions
        for i in range(5):
            mission = db.mission_repo.create(
                Mission(
                    campaign_id=campaign.id,
                    title=f"Mission {i}",
                    title_plain=f"Mission {i}",
                    description="Test",
                    category=InvestigationCategory.ARCHITECTURE,
                    difficulty=MissionDifficulty.QUICK,
                    status=MissionStatus.AVAILABLE,
                    time_estimate_minutes=5,
                    completion_condition="Complete the test",
                )
            )
            if i < 3:  # Complete first 3
                db.mission_repo.update_status(mission.id, MissionStatus.COMPLETED)

        assert db.mission_repo.count_completed(campaign.id) == 3
