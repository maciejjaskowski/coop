
Below you find a number of principles, the UI should abide.
Use playwright/chromium to go thruogh the app and verify whether each one of them holds.
Run tests and ad-hoc scripts with `scripts/ui_review_env.sh` (`run`, `python`, `free-port`, `check`); see `agents/TESTING.md` "UI test environment".
If not, state which principles are violated and for each violation explain your reasoning. Create a single document with links to screenshots if needed, so that the reader can easily understand what is wrong.
Create a version for agents as .jsonl file, and a html one that is reading this .jsonl file and rendering it along with screenshots or other images.
Feel free to use parallel agents to verify certain aspects.

## Review output

* Output lives in `tasks/review_ui/` (`findings.jsonl`, `screenshots/`).
* Schema and jq examples for agents: `tasks/review_ui/README.md`.
* Viewer: `tasks/review_ui/index.html` (static, reads `findings.jsonl`).
* View: `python3 -m http.server 8140 --directory tasks/review_ui`, then open http://localhost:8140/ (file:// does not work; the page offers a file picker as fallback).

Dokument z review zapisz w tasks/review_ui/ i scommituj.

# Principles
Kolejność zasad odpowiada priorytetom.

## View Utilization principle
* Is the space available on screen fully utilized, regardless of the screen size (assuming typical laptop screen sizes)


## At first glance principle
* Can one understand at first glance:
  - Which thread am I looking at?
  - What is this thread about? 
  - What part of the thread am I looking at? 
  regardless of where in the thread the user currently is?

## Compression principle
* Can the user always see the current state of shared understanding with the agent?
* Can the user hide any other, previous or otherwise not-up-to-date information with a single click?
* Is the agent actively managing the thread structure (sections etc.) and contents, so that the user can clearly see what ambiguities were not resolved, what decisions were taken?
* Is the agent answering with rich visualizations through iframes, d3 or otherwise?

## Experimentation principle
* Can the user influence how the agent behaves (hooks, prompts) within the app?


## No lost content principle
* Is the content user is entering not lost when the website updates with new content? 
* Is the content user is entering not lost when the website loses connection with server?
* Can the user see previous versions of a thread?
* Can the user search through previous versions of a thread? 
* Can the agent search through previous versions of a thread?


## No surprises principle
* Whenever user is entering new content, can he see the whole contents of his writing? 
* Whenever the agent is proposing a change (e.g. in Notatka wspólna), can the user fully and easily see what will change from what to what? 
* Whenever user sends something or creates something, he can immediately see this new content, regardless of whether it was already sent or communicated to agent?

## Simple verification principle
* Can the user verify claims made by agent during interactions relying only on the app?

## No ghosting principle
* Does the user always see whether an agent is working on a particular task and what is the status of responding/resolving? Whether the agent didn't die or change it plan?
* Is this reliable?

## No lost communication principle 
* Whenever the agent is changing something, can the user easily say what changed and where? 
* Whenever a message is sent, can the user trust it will eventually reach the agent? Even if network is down?

## Clean slate principle
* Can the user kill an agent and start a fresh one for a given thread? Will the agent be aware of current shared understanding with previous agent?

## Performance principle
* Any action performed by user, including switching between threads shouldn't take longer then 0.2 s, to get initial feedback and 0.5 s to complete (excluding waiting for agent to respond) even when the user works from Europe while the hub serves from the US.

## Touch target principle
* Does every interactive control (button, link, tag, toggle, checkbox) have a hit area of at least 24x24 CSS px on desktop and at least 44x44 CSS px on touch widths (<= 768 px), or enough spacing around it that a tap cannot hit a neighbour?
* The reviewer measures each control (for example with `getBoundingClientRect()` in playwright at 1280 px and at 375 px). The reviewer reports each smaller target as a finding with the measured size.
* Existing examples: the `+tag` button is about 28x16 px; the Send button is 66x38 px at 375 px (task `raise-send-button-touch-target`).
