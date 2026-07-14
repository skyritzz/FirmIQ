# Known Limitations

- Consistency check across 5 runs showed a 4/5 hallucination rate (80%) on this specific case — this is a strong, near-consistent model bias toward the dominant clause, not occasional variance. Temperature=0 recommended for judgment-pass determinism regardless. Mitigated by citation transparency; a larger model or cloud-hybrid deployment would likely resolve this directly.
