# archive/hmmm/: compressed or encoded modules

Erin's ruling (2026-12-08): compressed or encoded modules are kept here as-is
and are not restored. Code that runs from an encoded blob can't be reviewed in a
diff or checked against a spec. Each file below is byte-identical to its
archived copy.

A scan of all of archive/ on 2026-12-08 for zlib, base64, marshal, lzma, bz2,
`exec(` and long base64 literals found only one such module. archive/tools/
uses base64 only for wheel RECORD digests, and `verify_skill_lib_contracts.py`
`exec`s a readable parser file. That isn't encoding, and tools/ stays archived
under ruling 2.

## prime_independent_phase_milnor.py

- **Original path:** `src/ucns/prime_independent_phase_milnor.py`. It was
  created as a 6-line stub in e316366 (Erin Spencer, erin.eps.hovel), and its
  header was expanded by erinepshovel-code in de921dc.
- **What it is:** a 65-line wrapper (14,879 bytes, sha256 `999591d9...3f15`)
  that holds one zlib-compressed, base64-encoded string `_SOURCE_ZLIB_B64`. On
  import it runs `exec(compile(zlib.decompress(b64decode(...))))` into its own
  globals. Its comment says the readable source is "preserved in the signed
  research packet and strict patch", and that packet is not in this repo.
- **What it decodes to** (decoded on 2026-12-08 without being run): 781 lines,
  32,213 bytes, sha256
  `58e77183945019ecb2dd7cc9db68d13aacaf603b8bf368fa74447f3fe57514e2`, with 25
  top-level functions and classes.
  - Standard-library imports: collections, dataclasses, fractions,
    functools, gc, hashlib, itertools, json, math, pathlib, typing.
  - Third-party: numpy.
  - UCNS imports:
    - `mpfr_interval`: DEFAULT_PRECISION_BITS, MPInterval, cos_turn, flat_step_point, mpfr_version, sin_turn;
    - `prime_interval_boundaries`: CENTERLINE_SEPARATION_TARGET, HALF_WIDTH, RIBBON_SEPARATION_LOWER_BOUND, certify_prime_seven_boundaries;
    - `prime_phase_lift`: `_dataset`;
    - `prime_phase_lift_model`: `_min_gap`, `_mod1`, `_outer`;
    - `prime_smooth_ribbons`: SmoothPrimeRibbon, build_smooth_prime_five, build_smooth_prime_seven.
  - Public surface: an MPFR pair replay and certificate, a phase-sensitivity
    report, Fourier Milnor estimates and P7 triple resolution.
  - Side effects: the only file write is
    `write_independent_phase_milnor_family_certificate(path)`. It makes no
    network or subprocess calls.
- **Why it's here:** it is an encoded module. Even in readable form it would
  be blocked: it imports prime_phase_lift, prime_phase_lift_model and
  prime_smooth_ribbons, which depend on prime_phase_lift_data (FAILED, no
  reproducing construction), and prime_interval_boundaries. It also feeds
  prime_exact_milnor_alexander, which imports `P7_SPLIT_TRIPLES` from it.
