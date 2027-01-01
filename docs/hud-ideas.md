# Three ideas for the HUD

Today's HUD is pixel art in dark brick and covers a quarter of the screen, also when nothing is selected. Here are three that are painted like the land and the units (docs/painted.md). The owner chose **A, One Stroke** (docs/hud.md). B and C are only pictures here; their code and art are in commit d860f70, where `hud=b` and `hud=c` still play.

![The same moment](images/hud/ideas-side-by-side.jpg)

| covers of a 1600x900 screen | today | A | B | C |
| --- | --- | --- | --- | --- |
| nothing selected | 25.9% | 4.5% | 6.0% | 5.2% |
| one unit | 26.4% | 9.5% | 10.4% | 9.9% |
| an army of 24, six kinds | 26.4% | 12.1% | 12.6% | 13.0% |
| a building with a queue | 26.4% | 10.7% | 10.4% | 10.0% |

Measured as the share of pixels the HUD changes, groups and one alarm included.

## A, One Stroke

*Nothing until you select something; then one stroke of ink is pulled along the lower edge, just as long as what there is to say.*

- **Saves**: no boxes at all. All commands stand in one line, the letter under the picture and not on it. A power that is not ready shrinks to a dab with its time.
- **Charm**: the torn edge of the brush, the selected one stepping out of a dab of his owner's colour, a gold line under it.
- **Worse at**: a single unit of an army cannot be picked in it, only its kind (small bars show who is hurt). The stroke grows and shrinks, so a command is not always in the same place. It lies in the middle of the lower edge.
- Pictures: [idle](images/hud/ideas-a-idle.jpg), [one](images/hud/ideas-a-one.jpg), [army](images/hud/ideas-a-army.jpg), [building](images/hud/ideas-a-house.jpg)

## B, The Cairn

*Everything in the two lower corners, built of what the moor is made of: a map in wood and stone, and commands as stones laid on one another.*

- **Saves**: the middle is open down to the edge. There is a stone only for a command there is. Powers stand along the right edge.
- **Charm**: moss, fern and a flower on the map's frame, the selected one in a slice of a log.
- **Worse at**: the heaviest of the three, with the most ornament. Grey pictures on grey stones are the least readable. Map and commands are far apart for the eye.
- Up to 24 units each has its own small portrait, as today; above that, its kind.
- Pictures: [idle](images/hud/ideas-b-idle.jpg), [one](images/hud/ideas-b-one.jpg), [army](images/hud/ideas-b-army.jpg), [building](images/hud/ideas-b-house.jpg)

## C, A Hand of Cards

*You hold your army like cards: a card for each kind, and the one you command is drawn out of the hand.*

- **Saves**: 24 portraits become six cards. Stores are written on the map's own sheet. There is a ticket only for a command there is.
- **Charm**: the painted cards with a seal of wax for the number; powers are pennants in your colour that hang down when they are ready and are rolled up while they wait.
- **Worse at**: paper is bright and draws the eye more than ink. The map is at the upper right, which takes getting used to. Single units of an army cannot be picked in it, only kinds.
- Pictures: [idle](images/hud/ideas-c-idle.jpg), [one](images/hud/ideas-c-one.jpg), [army](images/hud/ideas-c-army.jpg), [building](images/hud/ideas-c-house.jpg)

## Recommendation

**C, with one thing of A.** It has the strongest idea of its own, shows an army best at a glance, and keeps the commands in the corner where the hand expects them. What should come from A: letters under the pictures or smaller, and quieter paper for the commands, so that they do not outshine the fight. If calm matters most, take A: it is the one that leaves the picture alone. B is the prettiest still life and the least clear in a fight.
