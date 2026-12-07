# UI review 1: stop-multiplying-poll-chains (HEAD 53c5d0e)

Verdict: APPROVED

Scope: behaviour in _template/doc.html (refreshState/poll split, v134). The diff touches doc.html (JS and a header comment only), agents/ui-inventory.md and one new test. No markup or CSS change.

Tests: test_0056_hand_over_actions_keep_one_poll_chain.py 1 passed; test_0011_0056_stop_agent_from_the_thread.py 45 passed.

Browser run (6 cases: 1440 en, 1280 pl, 768 en, 375 pl, 1440 pl, 375 en; 5 agents; 10 s windows):
- /api/state requests per 10 s: before 3-4, after 3-4 in every case (after 2 hand-over starts, own stop, agent stops, 1 failed stop, 3 extra starts). No growth.
- Agent list updates at once after each action (listener gone within 1.5 s). Failed stop keeps the agent listed.
- Failed stop: exactly one toast, correct en/pl text. No duplicates.
- No page errors. Only console error is the expected 500 from the mocked failed stop.
- No horizontal overflow at any width.
- Focus: typing in the visible comment textarea for 4 poll intervals plus a hand-over refresh kept focus and all typed text (1440 en, 375 pl).

Screenshots: tasks/review/stop-multiplying-poll-chains/screenshots-ui1/

Findings: none blocking. Note: the test tolerates +1 request; acceptable.
