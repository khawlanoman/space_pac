# Technical Decisions

## 1. programming language
+   Decision:  Python

+   reason: python was used to implement the game logic because it provides a clear syntax and 
    useful libraries

## 2. project Architecture

+   decision: separate backend and frontend responsibilities
+   reason:  separating game logic from rendering makes the project easier to maintain, test and develop collaboratively

## 3. maze Generation
-   decision: use a procedural maze generation algorithm
-   reason: this allows the game to generate mazes instead of depending entrely on manually create maps

## 4. ghost movement

-   decision: greedy algorithm 
-   reason: the objective was to make ghosts move through the maze  and  follow the player
according  to their states

## 5.  configuration mangment

-   decision: use pydantic for configuration  validation 
-   reason:  it helps validate configuration  values and detect invalid setting  before the  game starts

## 6. version control

-   decision: use git  and github
-   reason: version  contorl allows us to track change, manage collaboration and maintain project history

## 7. build and  execution 
    decision: use a makefile
    reason: it  provides simple commands to run and manage the project
