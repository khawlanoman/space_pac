
# Acceptance Test Plan

## 1. Objective

The objective of this test plan is to verify that
the Pac-Man game behaves correctly and satisfies
the project requirements.


## 2. Functional Tests

| ID | Feature | Test Description | Expected Result | Status |
|---|---|---|---|---|
| test1 | Game startup | Run the game | Game starts correctly |  Pass |
| test2 | Player movement | Move in different directions | Player moves correctly | Pass |
| test3 | Wall collision | Move towards a wall | Player cannot cross walls | Pass |
| test4 | Pacgum | Collect a Pacgum | Pacgum disappears and score increases | Pass|
| test5 | Super Pacgum | Collect a super Pacgum | Ghosts become frightened | Pass |
| test6 | Ghost movement | Observe ghost behavior | Ghosts move according to their AI |Pass |
| test7 | Player death | Collide with a dangerous ghost | Player loses a life | Pass |
| test8 | Game over | Lose all lives | Game over is displayed |  Pass |
| test9 | Level progression | Complete a level | Next level starts |  Pass |
| test10 | Highscores | Finish a game | Score is saved correctly |  Pass |
| test11 | Configuration | Load game configuration | Valid settings are loaded | Pass |

## 3. Integration Tests

| ID | Test | Expected Result | Status |
|---|---|---|---|
| I01 | Backend/frontend communication | Game state is correctly displayed | Pass |
| I02 | Player position synchronization | Displayed position matches game state | Pass |
| I03 | Score synchronization | HUD displays the correct score | Pass |

