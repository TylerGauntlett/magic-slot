# Origin prompts

This whole project, including the machine design, the software, the agent lanes and the coordination system in
this repo, was vibe coded from a handful of prompts written by Tyler. They are kept here verbatim, in the order
they were given, so anyone can see where the project started and how its direction changed.

These are a historical record. The current, authoritative requirements are in
[`REQUIREMENTS.md`](REQUIREMENTS.md) and the decisions that refined them are in [`decisions/`](decisions/).
Agents read this file for context only. Do not treat it as a task list.

---

## Prompt 1: the machine

### Background

- There are significant problems with maintaining and storing magic the gathering cards in bulk
- Without some physical way to organize the cards, you will never be able to quickly identify cards you are looking for
- In the current approach, it uses separating cards out by the type + color (ie red instant)
- When a desired card is being searched for, it can be found with less effort
- The other side of management is having a digitial representation of the physical cards
- This is needed for things like deck building/planning (ie moxfield)

### Problem

- There is significant overhead required to manually sync your decks with a digital source as they change over time
- Is it also too cumbersome to manually scan (using something like a phone app) and organize a constant wave of new cards

### Task

- Design a new machine that can take magic cards in as input, keeping track of the digital catalog as they exist in the machine, and is able to retrieve any specifically desired cards
- The machine should be able to accept a stack of magic cards as input, taking them and categorizing them away
- The machine could have it's own app for a catalog of the cards found inside
- From the app, it could return the desired card back to the user

### Considerations

- This is a significantly involved machine
- It would require a housing, belts, gears, motors, micro computer, lcd, etc to make this functional

### Constraints

- Housing must be able to be printed (in pieces as needed) on a Bambu labs A1 printer
- The computer can be a raspberry pi 4
- No knowledge on the belts, gears, motors, lcd

---

## Prompt 2: the self-building agent system

- The attached proposal is a significant scope project that contains many sub challenges. It includes everything from 3d modeling, robotics, assembly, driver level coding for hardware needs, application code for handling the camera + storage/retrieval algorithms, along with many other sub tasks. Each lane needs its own significant research, discovery, planning and execution.

- As a meta tool within this repo, design a system that can be employed to methodically decompose this project into completely sub tasks. These tasks should be agnatically worked with findings and next steps synthesized and shared back between the agents. There final result of the project should be a simple step-by-step assembly guide that any reasonably technical user could follow to build the complete system. It should use off the shelf items that can’t be 3d printed, 3d printer on an a1 printer whenever possible, and focus on building an MVP functional product. There should be simple user manuals that outline any assembly or setup instructions. All assets should be planned and clear method combining them together. https://github.com/TylerGauntlett/magic-slot could be a good place to coordinate and save work across lanes. Consider the use of scheduled agents that can run periodically to build the next feature in this project or any other alternative that allows the project to self build. Build a high level architecture that is human approved, then slowly start refining lanes and improving the fidelity until it is at a place where all pieces can be printed, all hardware can be ordered, all code can be loaded, and the device fully assembled

---

## Prompt 3: stop asking, keep working

- the current process asks far too many questions to the reviewer (see open PRs). This should instead work lanes as far as possible, making best judgement along the way. After building such a system, i should be provided a 3d demo of the whole process that can be reviewed. a final report on each sublane can also be reviewed but should work as far as possible to unblock themseleves. make this change, resolve existing PRs and re-enabled scheduled workers (they are off because it currently has nothing to do awaiting questions)

---

## Prompt 4: the demo comes first

- The demo high fidelity lane is one of the most important early as it aligns all other lanes. Move this to the top of the worker queue to be picked up next. this should include everything from a working model (that exists today) to a visual representation of things like the motors, belts, screen, power adapter, etc that would be required for the full build. this will help inform lanes on how their specific pieces fit together

---

## Prompt 5: modular boxes

- add a new requirement to the machine to ensure the boxes are modular and new ones can be added to the end. i envision the 2x2 being the smallest configuration (meaning all the components must fit in the base of only the first 2), then the additional 1x2 boxes can be added (meaning the right most boxes today when looking at it could be added). These should connect together such that the rail is automatically extended and contained within the box. this would allow the machine to "grow" in 1x2 sets as needed (this increases capacity with each box). the system should be able to detect how many boxes are connected and utalize the additional storage
