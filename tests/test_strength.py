"""Tests for passgen.strength"""

import math
import pytest

from passgen.strength import calculate_entropy, rate_strength, strength_report


class TestCalculateEntropy:
    def test_basic_calculation(self):
        # 16 chars from pool of 94: 16 * log2(94) ≈ 103.86
        result = calculate_entropy(16, 94)
        assert abs(result - 16 * math.log2(94)) < 0.001

    def test_zero_length_returns_zero(self):
        assert calculate_entropy(0, 94) == 0.0

    def test_pool_size_one_returns_zero(self):
        assert calculate_entropy(16, 1) == 0.0

    def test_longer_password_has_more_entropy(self):
        short = calculate_entropy(8, 94)
        long_ = calculate_entropy(16, 94)
        assert long_ > short

    def test_larger_pool_has_more_entropy(self):
        small_pool = calculate_entropy(16, 26)
        large_pool = calculate_entropy(16, 94)
        assert large_pool > small_pool


class TestRateStrength:
    def test_very_weak_below_28_bits(self):
        label, _ = rate_strength(10)
        assert label == "Very Weak"

    def test_weak_between_28_and_35(self):
        label, _ = rate_strength(30)
        assert label == "Weak"

    def test_reasonable_between_36_and_59(self):
        label, _ = rate_strength(50)
        assert label == "Reasonable"

    def test_strong_between_60_and_127(self):
        label, _ = rate_strength(100)
        assert label == "Strong"

    def test_very_strong_at_128_or_above(self):
        label, _ = rate_strength(128)
        assert label == "Very Strong"

    def test_returns_description_string(self):
        _, description = rate_strength(100)
        assert isinstance(description, str)
        assert len(description) > 0


class TestStrengthReport:
    def test_returns_all_required_keys(self):
        report = strength_report(16, 94)
        assert "entropy_bits" in report
        assert "rating" in report
        assert "description" in report
        assert "pool_size" in report

    def test_pool_size_preserved(self):
        report = strength_report(16, 94)
        assert report["pool_size"] == 94

    def test_entropy_rounded_to_one_decimal(self):
        report = strength_report(16, 94)
        # Check it has at most 1 decimal place
        assert report["entropy_bits"] == round(report["entropy_bits"], 1)

    def test_high_entropy_passwords_rated_strong(self):
        # length=32, pool=94 → ~208 bits → Very Strong
        report = strength_report(32, 94)
        assert report["rating"] in ("Strong", "Very Strong")

    def test_low_entropy_passwords_rated_weak(self):
        # length=4, pool=26 lowercase only → ~18.8 bits → Very Weak
        report = strength_report(4, 26)
        assert report["rating"] == "Very Weak"
