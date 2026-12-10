# Working on Wizzard

The cloud chat and the Windows chat share this repository. At the start of each Wizzard task, and when resuming an old conversation, read the current [game handoff](Documentation/Bellwake/HANDOFF.md) before editing or reporting progress. The target release is a native Unity application for standalone Meta Quest.

- Check `git status --short --branch` and `git remote -v`. Fetch `main` from the remote for `wsongit/Wizzard`. Its local name can be `wizzard` on Windows or `origin` in the cloud. Read the newest handoff directly with `git show FETCH_HEAD:Documentation/Bellwake/HANDOFF.md`, even when local Unity edits prevent a pull. With read-only web access, use the [handoff on main](https://github.com/wsongit/Wizzard/blob/main/Documentation/Bellwake/HANDOFF.md). If offline, identify the local revision you used.
- Compare the fetched revision with your checkout and inspect changes in the area you plan to touch. Preserve the user's uncommitted Unity and package changes. A fetch can read the other chat's work without changing the working tree.
- After changing the game, testing it, or discovering a blocker, update the handoff in the same commit when practical. Name the feature or files, where the check ran, what passed or failed, and what still needs testing. Give a reproducible command or a link to the evidence. Keep credentials and personal logs out of the repository.
- Before sharing an update, fetch again and reconcile any intervening entries. Preserve both chats' results. Report which branch or commit contains your work and whether it reached shared `main`. If you only have read access, give Winston a ready-to-paste handoff entry and identify any changes still local to that chat.

For a new chat, open the [copyable starting prompt](Documentation/Bellwake/HANDOFF.md#prompt-for-either-chat).
