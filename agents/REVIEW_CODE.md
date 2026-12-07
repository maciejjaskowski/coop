* To run UI tests, use `scripts/ui_review_env.sh run <file>` (see `agents/TESTING.md` "UI test environment"); do not build the PYTHONPATH command by hand.
* Are there any comments in the code? A comment in the code means the symbol naming must be improved. Propose a rename that will be in-line with CONTEXT.md. Propose new CONTEXT.md names if necessary.
* No magic constants and hardcoded values. Use config.yaml with override using env vars instead. 
* is agents/coop-api.md in-sync with the commited code?
* are agents/architecture.md implementation flags in-sync with the commited code?
* Czy nazwy plików testowych odpowiadają numerom i nazwom ADR? 