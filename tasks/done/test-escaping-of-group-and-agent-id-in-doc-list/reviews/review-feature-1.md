# Feature review 1: test-escaping-of-group-and-agent-id-in-doc-list

Verdict: APPROVED

Checks
1. AC 1 met: test routes `/api/docs` and `/api/groups` with a hostile group and two hostile agent ids.
2. AC 2 met: test asserts no window flag (3 flags), no injected element in `#list`, group heading text equals the group, `data-group` equals the group, each `data-agent` and visible text equals the agent id.
3. Test run: `1 passed` in 4.3 s (run outside the sandbox; the sandbox blocks the local port and the run hangs).
4. Own mutation 1, `<h2>` group unescaped in a git-archive copy: FAILS (`__pwn_group_img` flag set).
5. Own mutation 2, listener `data-agent` unescaped in a git-archive copy: FAILS (injected elements count 1, expected 0).
6. Test only. No production change. Matches the task note.

Findings: none.
