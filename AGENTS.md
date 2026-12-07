## Always practice red/green TDD
Every behavioral change starts with a test that fails for the right reason.

1. **RED** — write one test that expresses the behaviour you want, or that reproduces the bug
   through the public interface. Run it and read the failure. A test that passes on the first run,
   or fails with an unrelated error such as `ImportError`, proves nothing yet.
2. **GREEN** — write the smallest change that makes it pass, then run the tests again.
3. **REFACTOR** — clean up only once the tests are green. Never refactor while red.

Work in vertical slices: one test, then the code for it, then the next test. Do not write a batch
of tests up front and implement them all afterwards. Ask and wait for review and commit after every
minimal change.

## Do NOT update the CHANGELOG in PRs
This is to avoid conflicts between all PRs. Changelog should be updated right before the release.

Before the release, add a line to the "Unreleased" section of the CHANGELOG file for anything
an end user could notice: bug fixes, new features, new languages, dependency and support changes.
Follow the existing style and prefixes.

Purely internal work with no observable effect, a refactor, a typo in a comment, test-only
changes, does not need an entry.

## Update documentation and web demo
If any change is changing something what leaks to doc or the demo, it should be updated together.
