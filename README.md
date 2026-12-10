# CinderRPG perk planner

A perk planner for the [CinderRPG](https://store.bighatstudios.com) Minecraft server, made by Night.

**Open it:** https://faris25-dev.github.io/cinderrpg-perk-planner/

- Pick a class and subclass, click perks in the constellation to buy tiers (right-click removes one).
- See every perk's icon, description, per-tier numbers, "how it works" notes, point cost and the subclass/mastery level it needs.
- Totals per tree and for the whole build, with an optional class-point budget.
- Share a build: the link holds the whole build, or use **Copy build code** / **Copy as text** (for Discord).

The game rules match the CinderExtras Two mod: tiers cost 1 / 1 / 2 class points, capstones cost 1,
a capstone needs every perk in its line, and each subclass allows one capstone.

## Data

Perk data, icons and layout come from the CinderExtras Two mod (Dec 6E build), by Lucifer_WPF / BigHat Studios.
This is a fan-made tool and not an official BigHat Studios product.

`tools/` holds the page template, the compact data file and the scripts that rebuild it from a decompiled
copy of the mod. `index.html` is fully self-contained (data and icons inlined).
