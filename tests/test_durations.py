"""Spoken durations: hours, fractions, combined units, days, wake-word prefix."""
from __future__ import annotations

import pytest

from homeassistant.components import conversation
from homeassistant.core import Context, HomeAssistant

from custom_components.voice_timers.timer_manager import (
    format_duration,
    get_manager,
    parse_duration,
)

from .conftest import setup_voice_timers


@pytest.mark.parametrize(
    ("text", "seconds"),
    [
        ("10 minutes", 600),
        ("1 minute", 60),
        ("ten minutes", 600),
        ("twenty five minutes", 1500),
        ("90 minutes", 5400),
        ("one hundred twenty minutes", 7200),
        ("4 hours", 14400),
        ("an hour", 3600),
        ("a minute", 60),
        ("2.5 hours", 9000),
        ("1.5 hours", 5400),
        ("two and a half hours", 9000),
        ("1 and a half hours", 5400),
        ("an hour and a half", 5400),
        ("a minute and a half", 90),
        ("half an hour", 1800),
        ("1 hour 30 minutes", 5400),
        ("1 hour and 30 minutes", 5400),
        ("2 hours, 15 minutes and 10 seconds", 8110),
        ("four-hour", 14400),
        ("30 seconds", 30),
        ("2 days", 172800),
        ("a day", 86400),
        ("10", 600),
    ],
)
def test_parse_duration(text: str, seconds: int) -> None:
    assert parse_duration(text) == seconds


@pytest.mark.parametrize("text", ["", "laundry", "the oven", "hours", "an", "0 minutes"])
def test_parse_duration_rejects_non_durations(text: str) -> None:
    assert parse_duration(text) is None


def test_format_duration_days() -> None:
    assert format_duration(172800) == "2 days"
    assert format_duration(90000) == "1 day and 1 hour"


async def _converse(hass: HomeAssistant, text: str) -> str:
    result = await conversation.async_converse(hass, text, None, Context(), language="en")
    return result.response.speech["plain"]["speech"]


@pytest.mark.parametrize(
    ("text", "speech"),
    [
        ("set a timer for 4 hours", "Timer set for 4 hours."),
        ("set a timer for an hour", "Timer set for 1 hour."),
        ("set a timer for 2.5 hours", "Timer set for 2 hours and 30 minutes."),
        ("set a timer for an hour and a half", "Timer set for 1 hour and 30 minutes."),
        ("set a timer for 1 hour 30 minutes", "Timer set for 1 hour and 30 minutes."),
        ("set a timer for 2 days", "Timer set for 2 days."),
        ("set a laundry timer for 2 hours", "Laundry timer set for 2 hours."),
        ("set a laundry timer for 1.5 hours", "Laundry timer set for 1 hour and 30 minutes."),
        ("set a 2 hour timer for laundry", "Laundry timer set for 2 hours."),
        ("set a timer for 45 minutes called pizza", "Pizza timer set for 45 minutes."),
        ("set a timer for 2 hours for laundry", "Laundry timer set for 2 hours."),
        ("set a 30 second timer", "Timer set for 30 seconds."),
        ("so set a timer for 10 minutes", "Timer set for 10 minutes."),
        ("Alexa, set a pasta timer for 10 minutes", "Pasta timer set for 10 minutes."),
        ("Alexa so set a timer for 3 hours", "Timer set for 3 hours."),
    ],
)
async def test_set_timer_sentences(hass: HomeAssistant, text: str, speech: str) -> None:
    await setup_voice_timers(hass)
    assert await _converse(hass, text) == speech
    assert len(get_manager(hass).in_use_slots()) == 1


async def test_unparseable_duration_is_refused(hass: HomeAssistant) -> None:
    await setup_voice_timers(hass)
    assert await _converse(hass, "set a timer for the laundry") == (
        "Sorry, I didn't catch how long."
    )
    assert get_manager(hass).in_use_slots() == []
