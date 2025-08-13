**Student Name:** Nigar Ahmadova  
**Student ID:** 041211083  
**Course:** CST8279 - Intro to Computer Programming using Python  
**Semester:** 1  
**Assignment:** Food Rush - Catch the Good, Dodge the Junk

A tiny arcade game in Python + pygame. Move the blue tray to catch healthy food (green ovals) for points and avoid junk food (red diamonds) that costs lives. The game includes a title screen, game over screen with restart options, a high score, simple sound effects, and pause/resume option.

## Features
- Smooth 60 FPS movement and falling items
- Good food items (green ovals) = +10 points
- Junk food items (red diamonds) = −1 life when caught
- Dynamic difficulty: spawns speed up as score increases
- Title screen (start with Space/Enter or mouse click)
- Game Over screen with clear options (Restart / Title / Quit)
- High Score saved to `highscore.txt`
- Pause/Resume with P
- Simple sounds (generated at runtime; no asset files)
- During gameplay, ESC or window close ends the round → Game Over 

## Controls
- Left / Right Arrow — Move
- SPACE / ENTER — Start (title screen)
- P — Pause / Resume (gameplay)
- ESC —  
  - During gameplay: end the round → Game Over  
  - On Title / Game Over screens: quit the application
- Game Over options:  
  - R — Restart  
  - ENTER — Back to Title  
  - ESC — 
  
```
## Project Structure
FOODRUSH_GAME/
├─ food_rush.py         
├─ highscore.txt
├─ .gitignore
└─ README.md
```

## Requirements
- Python 3.9+
- pygame installation

## Install and Run
- git clone https://github.com/Nigar0826/FOODRUSH_GAME.git
- python -m pip install --upgrade pip
- python -m pip install pygame
- python food_rush.py 

