# NewtonRealms

Version 0.5.1. See [CHANGELOG.md](CHANGELOG.md) for what changed in each version.

A fantasy realm-trading board game for the MessagePad 2000/2100 (Newton OS 2.1), for two to six heroes. Any of them can be people sharing one Newton, or the Newton itself. It is a port of HollyRealms, with the same board, cards, prices and computer players.

![Rolling, a deed, a trade and an auction](screenshots.png)

## Rules

- Each time you pass the Gate you collect 200 gold.
- Land on an unclaimed space and you may claim it. If you don't, it is auctioned.
- Land on a rival's space and you pay rent. A whole set doubles the bare rent and lets you build up to three towers on each realm, then a castle.
- The dragon moves whenever anyone rolls doubles. No rent is paid where it sits.
- Taxes, fines and ransoms go into the Moonwell. Land there to take it all.
- The last hero standing wins, or the richest after 25 or 40 rounds.

| Hero | | |
|---|---|---|
| Sir Aldric | Knight | leaves the dungeon for free |
| Maelis | Wizard | half again as much gold from cards |
| Vex | Rogue | a tenth off every rent |
| Brunna | Dwarf | builds for a fifth less |
| Sylvar | Elf | 40 extra gold at the Gate |
| Morwen | Necromancer | a tenth more from every rent |

## Playing

**Menu > New game** picks who plays: tap a hero to change the seat between Human, Newton and Empty.

Tap a space to read its deed. Spaces of one set have the same picture. The strip on the inner edge shows the owner's letter (the hero's class) and the towers, and is gray when the space is pawned. Black tokens are people, white ones the Newton.

**Lands** builds, tears down, pawns and redeems. **Trade** makes an offer: tap spaces of either side to add them, and set the gold. Tap the board to hurry the Newton.

The **i** button has Help, About and Prefs (sound, and slow, normal or fast play). The game is kept when you close it, at any point.

## Installing

Install `NewtonRealms.pkg` (about 125 KB) like any other package. It works with the screen upright or sideways.

## Differences from HollyRealms

- Realm sets are told apart by pictures instead of colors.
- Giving up when in debt asks once more.
- The layout, pictures and sounds are new. The rules are not changed.

## Files

`NewtonRealms.pkg` is the package. `NewtonRealms.ns` and `NewtonRealms.f` (Mac line ends, for NTK) are joined from `src/` by `python3 pkg/join.py`: change things in `src/`. `tools/` makes the pictures, the sounds and the icon. `tests/` has a simulated Newton.

## Building with NTK 1.6.4

1. **File > New Project**, then **Project > Settings**: Application Name `NewtonRealms`, Application Symbol `NewtonRealms:fstltna`, Platform `Newton 2.1`.
2. Add `NewtonRealms.f` to the project.
3. **File > New Layout**, draw one plain **clView**, save it as `NewtonRealms.lyt`, add it and mark it as the main layout. Keep `NewtonRealms.f` above it.
4. Give the clView an **afterScript** slot:

   ```
   foreach slot, val in kRmBase do thisView.(slot) := val;
   ```

5. For the icon, copy `icon/NewtonRealms Icons` with its `.rsrc` and `.finf` entries into the BasiliskII shared folder and add it to the project.
6. **Project > Build Package**.

## Building without NTK

Build [tntk](https://github.com/ekoeppen/tntk) with `pkg/newt0-fixes.patch` applied, as in NewtonGo's README, then:

    python3 pkg/build.py ../tntk/build/tntk ../tntk/examples/native

## What's been tested

`python3 tests/test_game.py` plays whole games with the pen in a simulated Newton, and checks every card, the dungeon, debts, trades, auctions, and closing and reopening at every stage. With `-p` it tests the compiled package. With `-h HollyRealms.hws` it also compares the board, cards and prices with the original's source. Rents, costs, bids and proposed trades are compared with the original's formulas in random positions.

On [newton-re](https://github.com/dparnell/newton-re) the package has been installed, its screens looked at upright and sideways, and a 25-round game between three Newton players finished (`tests/run.ns`).

It has been run in Einstein, where 0.5.0 was hard to follow; 0.5.1 is slower.

**Not tested yet:** a whole game in Einstein, a real Newton, and building in NTK. Please look out for:

- whether the three speeds suit a real Newton
- whether the owner's letters and towers are easy to read
- turning the screen, and switching the Newton off, in the middle of a game

## License

GPL v3, see `LICENSE`. (C) 2026 Marisa Giancarla
