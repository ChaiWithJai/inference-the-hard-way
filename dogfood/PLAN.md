# Dogfood plan

One agent (Claude, in Claude Code) runs the full course on a real machine, records a trace of every step, and turns the traces into a worked example at the bottom of each lab page. Nothing goes into a worked example unless a trace file proves it.

## The machine

- MacBook Pro, Apple M4 Pro, 24 GB unified memory
- About 16 GB of free disk at the start
- macOS (Darwin 25.5.0), zsh
- Date of the run: 2026-07-01

## The loop

For each lab, the agent repeats the same cycle.

1. Read the lab page and the orientation once.
2. Run each step with the trace wrapper (`dogfood/bin/trace`), which saves the command, the working directory, the exit code, the timestamps, and the full output to a numbered file under `dogfood/traces/labXX/`.
3. Run the lab's Verify gate literally. If it fails, stop and debug before moving on, and keep the failing trace.
4. Record every measured number in `measurements.md`, as the course instructs.
5. Write down each footgun in `dogfood/FOOTGUNS.md` at the moment it happens, with the trace file that shows it.
6. If the course itself is wrong, write an incident entry in `dogfood/INCIDENTS.md` with the evidence, and later file a GitHub issue for it.

After the run, separate subagents write the per-lab worked examples from the traces, and a second set of subagents tries to refute every claim in those write-ups against the trace files. A claim that no trace supports gets cut.

## Why this shape (the practices it follows)

- **Evidence before belief.** The course's own Verify gate, applied to us. A worked example may only cite what a trace file shows. This is the same rule Claude Code follows for its own claims: run the command, read the output, then speak.
- **One writer for machine state.** The labs mutate shared state on one machine (clones, builds, model files), and the labs depend on each other's artifacts. So lab execution is sequential and inline, in one context. Subagents are used only where work is independent: authoring one lab's write-up, refuting one claim, building the UI. Parallel agents on shared mutable state corrupt each other.
- **Record at the moment, not from memory.** Footguns and incidents are logged when they happen, with the trace path, because reconstruction after the fact is where hallucination creeps in.
- **Adversarial verification.** The authors of the write-ups do not check themselves. A separate refutation pass, prompted to disprove each claim from the traces alone, decides what survives.
- **Separate the error classes.** A footgun is friction the course could warn about. An incident is a statement in the course that is wrong. The two get different callouts in the UI and only incidents become GitHub issues.
- **Clean up, keep the evidence.** Everything the run downloads or builds outside the repo gets removed at the end, and the removal itself is traced. The traces stay in the repo because they are the product.

## Known constraints, decided up front

- The FP16 Qwen3-8B baseline (16.38 GB) does not fit in the free disk. Lab 00 allows a Q4 baseline, so this run uses Q4 and records which, as the lab instructs.
- No iPhone or iPad is attached to this machine. Lab 09 becomes a reading exercise against Appendix D, which the README names as the fallback.
- Long downloads and builds run in the background, and the trace captures their full logs.

## Trace format

Each trace file is plain text and starts with a header:

```
# trace: lab00/03-clone-llamacpp
# cwd: /Users/jaybhagat/ithw
# cmd: git clone https://github.com/PrismML-Eng/llama.cpp
# start: 2026-07-01T14:02:11Z
# exit: 0
# end: 2026-07-01T14:02:58Z
```

The body is the raw stdout and stderr, unedited. Worked examples cite traces by path, e.g., `dogfood/traces/lab00/03-clone-llamacpp.txt`.

## Deliverables

1. `dogfood/traces/` — the evidence, one directory per lab.
2. `dogfood/notes/labXX.md` — one worked example per lab, every claim cited to a trace.
3. `dogfood/FOOTGUNS.md` — the friction list, each entry with its workaround and trace.
4. `dogfood/INCIDENTS.md` — where the course was wrong, each with evidence and a linked GitHub issue.
5. A progressive-disclosure section at the bottom of each lab page in the reader, closed by default, that shows the worked example, and a distinct callout style for incidents.
