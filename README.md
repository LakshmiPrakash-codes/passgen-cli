# passgen-cli

A command-line password generator I built to practice Python packaging and security concepts.

Generates cryptographically secure passwords with options to control character types, length, and count. Shows an entropy score so you actually know how strong the password is — not just a color bar that says "good job."

## Why I built this

I got tired of browser-based password generators that you just have to trust. Wanted something local, fast, and transparent about what it's actually doing.

Also used this project to learn how to properly package a Python CLI tool (pyproject.toml, entry points, editable installs).

## Install

```bash
git clone https://github.com/LakshmiPrakash-codes/passgen-cli.git
cd passgen-cli
pip install -e .
```

After that `passgen` works anywhere in your terminal.

## Usage

```bash
# basic
passgen --length 16

# no symbols, generate 5 at once
passgen --length 20 --no-symbols --count 5

# avoid characters that look alike (0 vs O, 1 vs l vs I)
passgen --length 24 --no-ambiguous

# see the entropy score
passgen --length 16 --strength

# save to file
passgen --length 32 --count 3 --save
passgen --length 16 --save --output work.txt
```

## Options

| Flag | What it does |
|---|---|
| `--length N` | Password length, 4 to 256. Required. |
| `--count N` | How many to generate (default 1) |
| `--no-symbols` | Skip `!@#$%` etc |
| `--no-numbers` | Skip digits |
| `--no-uppercase` | Skip A-Z |
| `--no-ambiguous` | Skip `0 O 1 I l` — the ones that look identical in some fonts |
| `--strength` | Print entropy in bits + a strength label |
| `--save` | Append to file (default: passwords.txt) |
| `--output FILE` | Custom filename for --save |

## Tests

```bash
pip install pytest
pytest
```

35 tests covering pool construction, character guarantees, entropy math, and edge cases.

## Notes

Uses `secrets.choice` instead of `random.choice`. The difference matters — `random` uses Mersenne Twister which is designed for simulations and its internal state can be reconstructed. `secrets` calls the OS random source directly (`/dev/urandom` on Linux, `CryptGenRandom` on Windows).

One thing I made sure to handle: if you pass `--no-symbols` the generator doesn't just *try* to avoid symbols — it guarantees at least one digit appears, at least one uppercase appears, etc. A lot of generators skip this and you end up with passwords that technically meet the rules but accidentally miss character types.
