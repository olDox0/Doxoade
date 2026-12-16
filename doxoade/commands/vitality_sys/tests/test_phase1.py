# doxoade/commands/vitality_sys/tests/test_phase1.py
"""Testes puros da Fase 1; dados sintéticos, sem DB e sem chaves reais."""
from datetime import date, datetime, timezone
import json
import tempfile
import unittest
from pathlib import Path

from doxoade.commands.vitality_sys.config import (
    CONFIG_SCHEMA_VERSION,
    VitalityConfigError,
    load_settings,
    save_settings,
)
from doxoade.commands.vitality_sys.models import (
    CheckIn,
    CheckInSource,
    CheckInStatus,
    QuestionnaireAction,
    QuestionnaireAnswers,
    QuestionnaireResult,
    VitalitySettings,
)
from doxoade.commands.vitality_sys.payload_codec import (
    PAYLOAD_SCHEMA_VERSION,
    PayloadCodecError,
    decode_checkin,
    encode_checkin,
)
from doxoade.commands.vitality_sys.questionnaire import validate_answers
from doxoade.commands.vitality_sys.scheduler import evaluate_checkin, next_checkin_at


UTC = timezone.utc


class ModelTests(unittest.TestCase):
    def test_scores_accept_zero_and_ten(self):
        answers = QuestionnaireAnswers(mood=0, energy=10)
        self.assertEqual((answers.mood, answers.energy), (0, 10))

    def test_scores_reject_bool_and_out_of_range(self):
        for mood in (True, -1, 11, 2.5):
            with self.subTest(mood=mood):
                with self.assertRaises(ValueError):
                    QuestionnaireAnswers(mood=mood, energy=5)

    def test_questionnaire_result_action_contract(self):
        with self.assertRaises(ValueError):
            QuestionnaireResult(QuestionnaireAction.SUBMIT)
        with self.assertRaises(ValueError):
            QuestionnaireResult(QuestionnaireAction.SKIP, QuestionnaireAnswers(4, 5))
        self.assertEqual(
            QuestionnaireResult(QuestionnaireAction.SKIP).answers,
            None,
        )

    def test_token_is_hidden_from_repr(self):
        from doxoade.commands.vitality_sys.models import CheckInSession
        session = CheckInSession("sensitive-token", "personal", date(2026, 1, 1), datetime(2026, 1, 1, tzinfo=UTC))
        self.assertNotIn("sensitive-token", repr(session))


class QuestionnaireTests(unittest.TestCase):
    def test_blank_note_becomes_none_and_unicode_is_preserved(self):
        blank = validate_answers(QuestionnaireAnswers(5, 4, "  \n  "))
        self.assertIsNone(blank.daily_note)
        note = "  Café 東京\nsegunda linha  "
        normalized = validate_answers(QuestionnaireAnswers(5, 4, note))
        self.assertEqual(normalized.daily_note, "Café 東京\nsegunda linha")


class ConfigTests(unittest.TestCase):
    def test_missing_config_returns_disabled_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            settings = load_settings(Path(directory) / "missing.json")
        self.assertFalse(settings.enabled)
        self.assertIsNone(settings.daily_time)
        self.assertIsNone(settings.timezone_name)

    def test_config_round_trip(self):
        settings = VitalitySettings(
            enabled=True,
            daily_time="08:45",
            timezone_name="UTC",
            grace_period_minutes=45,
            reservation_ttl_seconds=120,
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "vitality" / "settings.json"
            save_settings(settings, path)
            loaded = load_settings(path)
            self.assertEqual(loaded, settings)
            raw = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(raw["schema_version"], CONFIG_SCHEMA_VERSION)
        self.assertNotIn("mood", raw)
        self.assertNotIn("daily_note", raw)

    def test_unknown_schema_version_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            path.write_text('{"schema_version": 99, "settings": {}}', encoding="utf-8")
            with self.assertRaises(VitalityConfigError):
                load_settings(path)

    def test_invalid_timezone_is_rejected(self):
        with self.assertRaises(ValueError):
            VitalitySettings(enabled=True, daily_time="09:00", timezone_name="Not/AZone")


class SchedulerTests(unittest.TestCase):
    def make_settings(self, **overrides):
        values = {
            "enabled": True,
            "daily_time": "09:00",
            "timezone_name": "UTC",
            "grace_period_minutes": 60,
            "reservation_ttl_seconds": 300,
        }
        values.update(overrides)
        return VitalitySettings(**values)

    def test_window_is_half_open(self):
        settings = self.make_settings()
        before = evaluate_checkin(datetime(2026, 5, 1, 8, 59, tzinfo=UTC), settings, None)
        due = evaluate_checkin(datetime(2026, 5, 1, 9, 30, tzinfo=UTC), settings, None)
        closed = evaluate_checkin(datetime(2026, 5, 1, 10, 0, tzinfo=UTC), settings, None)
        self.assertEqual(before.reason, "not_yet_due")
        self.assertTrue(due.due)
        self.assertEqual(closed.reason, "window_expired")

    def test_terminal_and_pending_states(self):
        settings = self.make_settings()
        now = datetime(2026, 5, 1, 9, 15, tzinfo=UTC)
        self.assertEqual(evaluate_checkin(now, settings, CheckInStatus.COMPLETED).reason, "already_completed")
        self.assertEqual(evaluate_checkin(now, settings, CheckInStatus.SKIPPED).reason, "already_skipped")
        self.assertEqual(evaluate_checkin(now, settings, CheckInStatus.PENDING).reason, "in_progress")

    def test_next_occurrence_is_future(self):
        settings = self.make_settings()
        result = next_checkin_at(datetime(2026, 5, 1, 10, 0, tzinfo=UTC), settings)
        self.assertEqual(result, datetime(2026, 5, 2, 9, 0, tzinfo=UTC))

    def test_spring_gap_moves_forward_by_gap(self):
        settings = self.make_settings(
            daily_time="02:30",
            timezone_name="America/New_York",
            grace_period_minutes=60,
        )
        now = datetime(2026, 3, 8, 7, 45, tzinfo=UTC)
        result = evaluate_checkin(now, settings, None)
        self.assertTrue(result.due)
        self.assertEqual(result.window_closes_at.astimezone(UTC), datetime(2026, 3, 8, 8, 30, tzinfo=UTC))

    def test_fall_ambiguity_uses_first_occurrence(self):
        settings = self.make_settings(
            daily_time="01:30",
            timezone_name="America/New_York",
            grace_period_minutes=60,
        )
        now = datetime(2026, 11, 1, 6, 15, tzinfo=UTC)
        result = evaluate_checkin(now, settings, None)
        self.assertTrue(result.due)
        self.assertEqual(result.window_closes_at.astimezone(UTC), datetime(2026, 11, 1, 6, 30, tzinfo=UTC))

    def test_naive_now_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_checkin(datetime(2026, 5, 1, 9, 30), self.make_settings(), None)

    def test_string_status_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_checkin(
                datetime(2026, 5, 1, 9, 30, tzinfo=UTC),
                self.make_settings(),
                "completed",
            )

    def test_disabled_settings_never_offer_checkin(self):
        result = evaluate_checkin(
            datetime(2026, 5, 1, 12, 0, tzinfo=UTC),
            VitalitySettings(),
            None,
        )
        self.assertFalse(result.due)
        self.assertEqual(result.reason, "disabled")


class PayloadCodecTests(unittest.TestCase):
    def build_checkin(self):
        return CheckIn(
            record_id="record-test-1",
            context_id="personal",
            timestamp_utc=datetime(2026, 5, 1, 12, 30, tzinfo=UTC),
            local_date=date(2026, 5, 1),
            timezone_name="America/Sao_Paulo",
            answers=QuestionnaireAnswers(0, 8, "Dia produtivo.\nCafé e foco."),
            source=CheckInSource.CLI,
            schema_version=PAYLOAD_SCHEMA_VERSION,
        )

    def test_json_round_trip(self):
        original = self.build_checkin()
        encoded = encode_checkin(original)
        self.assertIsInstance(encoded, bytes)
        self.assertEqual(decode_checkin(encoded), original)

    def test_unsupported_schema_fails_closed(self):
        payload = encode_checkin(self.build_checkin()).decode("utf-8")
        document = json.loads(payload)
        document["schema_version"] = 99
        with self.assertRaises(PayloadCodecError):
            decode_checkin(json.dumps(document))

    def test_duplicate_keys_fail_closed(self):
        with self.assertRaises(PayloadCodecError):
            decode_checkin('{"schema_version":1,"schema_version":1}')


if __name__ == "__main__":
    unittest.main()
