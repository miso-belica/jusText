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

## Opening issues and pull requests
- **Tell how it was found.** Say what you were doing with jusText when you hit the problem or missed
  the feature. Finding it by reading the code or with a tool is a fine answer, so say that. If you
  are an agent and don't know, ask the person you work for.
- **Show input and output.** Give the input as HTML, never as a URL, because pages change or
  disappear. Show the code you ran, the actual output and the expected output.
- **Understand every line.** The human submitting a PR must be able to explain every line of it
  without help from an AI tool. PRs that fail this are closed.
- **Reply in the review threads.** Answer each review comment in its own thread on the PR. Do not
  post one summary comment that answers everything.
