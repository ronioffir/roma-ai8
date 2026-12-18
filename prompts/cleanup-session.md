# Cleanup session prompts (after class, 18 December 2026)

**Status:** verbatim. These are the user's prompts from the Claude Code session that reviewed and
cleaned up the project after the classroom work. Claude Code's replies are not included. The
session made no new model runs and changed no experimental data.

## Prompt 1: repository review

```text
We are continuing an existing university project that we started in class.

Please review the entire repository, including the README, source files, documentation, Git history, and available branches.

I want you to:
- Understand the project's purpose and structure.
- Identify what has already been implemented.
- Identify where we left off.
- Identify any unfinished tasks or existing issues.
- Explain what our next steps should be.

Do not modify, delete, or create any files yet. Wait for my approval before making changes.

Communicate with me in Hebrew.
```

## Prompt 2: read-only audit for slides 29–41

```text
We are continuing our university L08 project.

The scope of the current assignment is slides 29–41 of L08 Evals: Translation Loop. Do not start the homework from slide 42 onward.

All 12 classroom stages appear to have been implemented.

Before making changes, perform a read-only audit of the repository, focusing on:

1. Verify that all required files and outputs for the 12 classroom stages exist.
2. Check the inconsistency between evals.md and results/confusion.md regarding human labels and accuracy.
3. Check that all statistics in evals.md match the latest CSV files and ab.md.
4. Verify that the statistical conclusions are correct.
5. Identify how to shorten evals.md to one page, as required by the lecturer.
6. Identify outdated information in README.md.
7. Check whether any required documentation is missing.

Preserve all existing experimental data, logs, and results.

Do not rerun the experiments, generate new results, modify files, or push anything to GitHub yet.

First present a detailed audit and a proposed correction plan in Hebrew. Wait for my approval.
```

## Prompt 3: the slides

The local home-folder path is shortened to `~` for privacy. Otherwise this is verbatim.

```text
~/Desktop/L08-Evals-Translation-Loop_slides.html
```

## Prompt 4: prompts, screenshots and submission check

```text
Additional requirements for the project cleanup:

1. Prompts documentation:
- Collect all available original prompts used throughout the classroom assignment.
- Organize them chronologically by stages 1–12 (slides 29–40).
- Save each stage in a separate Markdown file inside prompts/.
- Include a README.md inside prompts/ explaining the purpose of each prompt.
- Preserve the original wording whenever available.
- If an original prompt is unavailable, explicitly mark any reconstructed prompt as reconstructed.
- Include the prompts from our current project cleanup session in a separate file.

2. Screenshots and visual evidence:
- Audit all existing screenshots and generated images.
- Verify that every image opens correctly and is not corrupted.
- Check all relative image paths and Markdown references.
- Fix broken image links in README.md and evals.md.
- Collect all available screenshots documenting the classroom work.
- Organize screenshots with descriptive filenames by assignment stage.
- Include the newly generated graphs.
- Do not fabricate screenshots, terminal outputs, or evidence of completed work.

3. Final submission verification:
- Verify that all required files, prompts, screenshots, graphs, results, and logs are tracked or ready to be tracked by Git.
- Check that .gitignore does not accidentally exclude required submission files.
- Ensure no credentials, API keys, or private information are included.
- Provide a list of missing screenshots or original prompts that cannot be recovered.

Do not commit or push anything until I approve.

Communicate with me in Hebrew.
```
