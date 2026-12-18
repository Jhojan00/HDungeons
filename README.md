# HDungeons
HDungeons is a procedurally generated ASCII game where your only objective is to find your soul, which was stolen by an evil being.

![Gameplay](./assets/game.gif)

## Running the project
This project was developed and tested for Python `3.15.2`. Other versions may work but are not guaranteed.

### 1. Clone the repository
Clone the repo to your local machine:
```bash
git clone https://github.com/Jhojan00/HDungeons.git
cd HDungeons
```

### 2. Create virtual environment
In order to run the project it is recommended to use a virtual environment to avoid dependency conflicts:
```bash
python -m venv .venv
```

Linux (Bash):
```bash
source .venv/bin/activate
```

Windows (CMD):
```
.venv\Scripts\activate # CMD (Windows).
```

### 3. Install dependencies
In the root of the project run the following command:
```bash
pip install -r requirements.txt
```

This will install `blessed` which renders the game to your terminal and handles input.

### 4. Run the game
Finally, run the game:
```bash
python main.py
```

### 5. Controls
- (w) go up.
- (a) go left
- (s) go down.
- (d) go right.
- (q) quit the game.

### 6. Your goal
As the old man said, your only goal is to find your soul without losing your mind. Then you can escape and hear some advice.

### 7. (Optional) Tuning your game
<details>
<summary>Instructions</summary>
HDungeons can be changed in any way you want using the constants in the `main.py` file:

#### Random World Generation Parameters
The following variables let you control how big the world and the final rooms are.
- SEED
- BSP_WIDTH
- BSP_HEIGHT
- BSP_MIN_WIDTH
- BSP_MIN_HEIGHT


#### Rendering Parameters
The following variables let you control how to render your game and how fast to do it:
- SCREEN_WIDTH
- SCREEN_HEIGHT
- FRAME_DURATION

#### World/RNG Parameters
The following variables let you control the probability of souls per room and the player's soul in the world:
- SOUL_PROB
- YOUR_SOUL_PROB

#### Scenes Parameters
The following variables let you control the scenes in the game.
- SKIP_INTRO
- INTRO
- MESSAGES
- WIN_MESSAGE

#### Other configuration
Anything can be changed and you have the power to modify other parameters of the classes.
</details>


## Running the tests
The tests are made with the standard library package **unittest**, so you don't have to install any extra libraries, just make sure to run the script in bash or in a similar shell:
```bash
./test.sh
```

## How it works
HDungeons is divided into different modules and classes, each one with a specific goal.

![Modules diagram](./diagrams/modules.png)

### Generation
Generation is the core of the project. It builds the dungeon using Binary Space Partitioning also called BSP. The process of generation can be summarized in the following steps:

Cutting:

1. Generate a plane of the given `width` and `height`.
2. Start *cutting* the plane to make smaller BSPs; a cut can be vertical or horizontal and it's chosen randomly when the two options are valid.
    1. If the dimensions of the two children are greater than the `min_width` and `min_height`, cut the parent BSP and go to step two with the two children.
    2. Otherwise, stop (the current BSP is a leaf).
3. Connect the BSPs using an undirected graph.
    1. For every sibling node connect them if they overlap along the cut axis.

![Dungeon generation and connections](./assets/generation.gif)

### World
World is the actual dungeon. Its purpose is to transform a BSP into an easier representation (the World class) and handle room and loot creation. 
### State
Controls all the game state, positions, world generation, etc.
### Camera
Handles rendering using the current room the player is in.
### Buffer
Handles buffer projection and writing.
### Player
Manages player data such as name, position and souls.
### UI
Handles the final buffer writing and projection, scenes, controls and information.
### Main
Puts everything together into a game loop and is the starting point of the project.


## What I learned
I learned a lot during this project but the biggest problems I had when developing it were:

### Room connections
Since the start of the project, I couldn't figure out how to connect rooms properly. At first the rooms shrank inside their partitions, making it impossible to connect them using overlapping borders. I tried using other techniques such as distance, overlapping, ranking, etc. But nothing worked.
Finally, I decided to not shrink the rooms inside their partitions and just use overlapping borders; this made the dungeon look less natural, but connections were easier to implement and more consistent.

### Camera rendering + Flickering
Camera rendering was a challenge because I had to render a mathematical plane (*Room*) inside a buffer, which worked very differently. I had many index errors while trying to figure out how to do it. I finally solved it by first rendering the room into a buffer and then projecting one buffer into another with the overlapping relative coordinates of both.

Lastly, did you know that terminals were not invented to support high FPS? Well, I had a hard time figuring this out; the solution was to use a main buffer where you write everything you want to print, and then push the entire update in one shot.

## Known Limitations
1. Tests only cover math, BSP and world generation.
2. Rooms are not shrunk inside their partitions, so worlds with similar parameters look almost the same. 
3. The room connection algorithm is slow.
4. The main currency (*souls*) has no use yet.
5. Some doorways may be inaccessible. When two rooms share only a very short section of wall, the doorway can end up in a corner, where the player can't reach it.

## Creating the diagrams
Diagrams are generated with the following script:
```bash
./diagrams.sh
```

Make sure to have [d2](https://d2lang.com/) installed and available on your path.

## References
- [Blessed documentation](https://blessed.readthedocs.io/en/latest/).


