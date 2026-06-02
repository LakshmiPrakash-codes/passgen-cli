"""Tests for passgen.generator"""

import string
import pytest

from passgen.generator import (
    AMBIGUOUS_CHARS,
    build_pool,
    build_required_sets,
    generate_password,
)


class TestBuildPool:
    def test_includes_lowercase_always(self):
        pool = build_pool(use_symbols=False, use_numbers=False, use_uppercase=False)
        assert all(c in pool for c in string.ascii_lowercase)

    def test_includes_uppercase_when_enabled(self):
        pool = build_pool(use_uppercase=True)
        assert any(c in pool for c in string.ascii_uppercase)

    def test_excludes_uppercase_when_disabled(self):
        pool = build_pool(use_uppercase=False)
        assert not any(c in pool for c in string.ascii_uppercase)

    def test_includes_digits_when_enabled(self):
        pool = build_pool(use_numbers=True)
        assert any(c in pool for c in string.digits)

    def test_excludes_digits_when_disabled(self):
        pool = build_pool(use_numbers=False)
        assert not any(c in pool for c in string.digits)

    def test_includes_symbols_when_enabled(self):
        pool = build_pool(use_symbols=True)
        assert any(c in pool for c in string.punctuation)

    def test_excludes_symbols_when_disabled(self):
        pool = build_pool(use_symbols=False)
        assert not any(c in pool for c in string.punctuation)

    def test_no_ambiguous_chars_when_excluded(self):
        pool = build_pool(exclude_ambiguous=True)
        assert not any(c in pool for c in AMBIGUOUS_CHARS)

    def test_ambiguous_chars_present_by_default(self):
        pool = build_pool(use_numbers=True, use_uppercase=True, exclude_ambiguous=False)
        assert any(c in pool for c in AMBIGUOUS_CHARS)

    def test_no_duplicate_characters_in_pool(self):
        pool = build_pool()
        assert len(pool) == len(set(pool))


class TestGeneratePassword:
    def test_correct_length(self):
        pool = build_pool()
        pw = generate_password(16, pool)
        assert len(pw) == 16

    def test_all_chars_from_pool(self):
        pool = build_pool()
        pw = generate_password(32, pool)
        assert all(c in pool for c in pw)

    def test_contains_lowercase(self):
        pool = build_pool(use_symbols=True, use_numbers=True, use_uppercase=True)
        required = build_required_sets(True, True, True)
        # Run many times to defeat random variation
        for _ in range(20):
            pw = generate_password(20, pool, required)
            assert any(c in string.ascii_lowercase for c in pw)

    def test_contains_uppercase_when_required(self):
        pool = build_pool(use_uppercase=True)
        required = build_required_sets(False, False, True)
        for _ in range(20):
            pw = generate_password(10, pool, required)
            assert any(c in string.ascii_uppercase for c in pw)

    def test_contains_digit_when_required(self):
        pool = build_pool(use_numbers=True)
        required = build_required_sets(False, True, False)
        for _ in range(20):
            pw = generate_password(10, pool, required)
            assert any(c in string.digits for c in pw)

    def test_contains_symbol_when_required(self):
        pool = build_pool(use_symbols=True)
        required = build_required_sets(True, False, False)
        for _ in range(20):
            pw = generate_password(10, pool, required)
            assert any(c in string.punctuation for c in pw)

    def test_too_short_for_requirements_raises(self):
        pool = build_pool()
        required = build_required_sets(True, True, True)  # 4 sets
        with pytest.raises(ValueError, match="too short"):
            generate_password(3, pool, required)

    def test_passwords_are_not_all_identical(self):
        pool = build_pool()
        passwords = {generate_password(20, pool) for _ in range(10)}
        # Extremely unlikely all 10 are the same
        assert len(passwords) > 1

    def test_no_ambiguous_chars_when_excluded(self):
        pool = build_pool(use_numbers=True, use_uppercase=True, exclude_ambiguous=True)
        required = build_required_sets(False, True, True, exclude_ambiguous=True)
        for _ in range(30):
            pw = generate_password(20, pool, required)
            assert not any(c in AMBIGUOUS_CHARS for c in pw)
