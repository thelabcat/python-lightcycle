#!/usr/bin/env python3
"""Lightcycle

A simple clone of the game Lightcycle from the movie TRON.
- Sound effects.
- Hard-coded graphics.
- Fallback stubs if sounds are missing.

S.D.G"""

# Modules
import os
import sys
import time
import pygame
from pygame.locals import *
from pygame.color import THECOLORS

# Initialize PyGame
pygame.init()

# Script path, so can be run from anywhere.
# This "if" statement may be unnecessary.
if not sys.path[0]:
    PATH = sys.path[1]
else:
    PATH = sys.path[0]


# /-- U S E R  S E T T I N G S --\
# Grid dimensions (in terms of 4-ways which the bikes can operate on)
GRID_WIDTH = 30
GRID_HEIGHT = 30

# One cell's edge length (cells are always square)
GRID_PIX_SIZE = 20

# Bike speed on screen in pixels (per single frame). To find cells per second,
# divide GRID_PIX_SIZE by this and multiply by FPS.
BIKE_PIX_SPEED = 5

# Game background color
BACKGROUND_COLOR = (0, 0, 0, 255)

# Font for titles and main messages
LARGE_FONT = pygame.font.Font("freesansbold.ttf", 60)

# Font for subtitles and additional information
SMALL_FONT = pygame.font.Font("freesansbold.ttf", 30)

# Width of wall trail left behind by each bike
WALL_WIDTH = 8

# Radius of cirlces drawn at wall turns to smooth them
TURN_RADIUS = int(WALL_WIDTH / 2)

# Bike dimensions (drawing code is in Game object)
BIKE_RADIUS = 13
BIKE_RIM = 2

# Color of grid lines
GRID_COLOR = THECOLORS["lightgrey"]

# Color of bikes' rims
BIKE_RIM_COLOR = THECOLORS["darkgrey"]

# "Press this to start."
START_KEY = K_SPACE

# Key to change modes
MODECHANGE_KEY = K_RSHIFT

# Time to wait after game end before declaring winner.
DECLARE_DELAY = 2.75

# Time between pressing the start key and the bikes start moving.
# Should be an integer.
COUNTDOWN_TIME = 3

# Game FPS
FPS = 50
# \------------------------------/

# Display size, based on grid size. An (x, y) tuple.
DISP_SIZE = ((GRID_WIDTH + 1) * GRID_PIX_SIZE, (GRID_HEIGHT + 1) * GRID_PIX_SIZE)

# Possible bike velocities, in arrow key order
VELOCITIES = ((0, -1), (0, 1), (1, 0), (-1, 0))

# In the order of their matching velocities, the indexes of the velocities' opposites.
OPPOSING = (1, 0, 3, 2)

# How much to magnify move ratings before integer-ing.
RATING_RES = 100

# Number of modes, used in mode selection code
MODES = 3

# Bike stati
ALIVE = "alive"
CRASHED = "crashed"
TIED = "tied"

# Settings for gold bike
GOLD_BIKE_KEYS = (K_w, K_s, K_d, K_a)
GOLD_BIKE_STARTPOS = [0, int(GRID_HEIGHT / 2 + 0.5) - 1]
GOLD_BIKE_FACING = 2
GOLD_COLOR = THECOLORS["gold"]
GOLD_WALL = "GW"

# Settings for blue bike
BLUE_BIKE_KEYS = (K_UP, K_DOWN, K_RIGHT, K_LEFT)
BLUE_BIKE_STARTPOS = [GRID_WIDTH - 1, int(GRID_HEIGHT / 2 + 0.5) - 1]
BLUE_BIKE_FACING = 3
BLUE_COLOR = THECOLORS["skyblue"]
BLUE_WALL = "BW"

# Color of tie text and related graphics
# Just average the gold and blue colors
TIE_COLOR = tuple((g + b) / 2 for g, b in zip(GOLD_COLOR, BLUE_COLOR))

# Texts for varous occasions
TITLE_TEXT = LARGE_FONT.render("LIGHTCYCLE", False, THECOLORS["black"], THECOLORS["white"])
PRESS_START_TEXT = LARGE_FONT.render(f"Press {pygame.key.name(START_KEY)} to start.", False, THECOLORS["white"])

PVP_TEXT = SMALL_FONT.render("Player vs. Player", False, THECOLORS["black"], THECOLORS["green"])
PVC1_TEXT = SMALL_FONT.render("Player (gold) vs. Computer (blue)", False, THECOLORS["black"], THECOLORS["green"])
PVC2_TEXT = SMALL_FONT.render("Computer (gold) vs. Player (blue)", False, THECOLORS["black"], THECOLORS["green"])

# Assembled list of mode texts as they are indexed by Game.mode
MODE_TEXTS = (PVP_TEXT, PVC1_TEXT, PVC2_TEXT)

MODECHANGE_TEXT = SMALL_FONT.render(f"Press {pygame.key.name(MODECHANGE_KEY)} to change modes", False, THECOLORS["black"], THECOLORS["yellow"])

GOLD_WON_TEXT = LARGE_FONT.render("Gold won!", False, THECOLORS["black"], GOLD_COLOR)
BLUE_WON_TEXT = LARGE_FONT.render("Blue won!", False, THECOLORS["black"], BLUE_COLOR)
TIE_TEXT = LARGE_FONT.render("It's a Tie!", False, THECOLORS["black"], TIE_COLOR)

# Assembled dictionary of winner texts keyed by matching winning status
WINNER_TEXTS = {GOLD_WALL: GOLD_WON_TEXT, BLUE_WALL: BLUE_WON_TEXT, TIED: TIE_TEXT}

# Text positions
TITLE_TEXT_POS = (DISP_SIZE[0] / 2 - TITLE_TEXT.get_width() / 2, DISP_SIZE[1] / 4)
START_TEXT_POS = (DISP_SIZE[0] / 2 - PRESS_START_TEXT.get_width() / 2, DISP_SIZE[1] * 0.6)
MODECHANGE_TEXT_POS = (DISP_SIZE[0] / 2 - MODECHANGE_TEXT.get_width() / 2, DISP_SIZE[1] * 0.5)
mt_poss = []
for mt in MODE_TEXTS:
    mt_poss.append((DISP_SIZE[0] / 2 - mt.get_width() / 2, DISP_SIZE[1] * 0.4))

MODE_TEXTS_POSS = mt_poss[:]
# Other text positions are calculated using center_text method


# Load sound files
SOUND_FILES = {
    "start": "bikes start.wav",
    "running": "bikes running.wav",
    "death": "bike death.wav",
    "turn": "bike turn.wav",
    }

THEME_FILE = "TRON repeatable 1.wav"
sounds = {}


class DummySound:
    """Dummy sound object to use if files cannot be found"""
    def __init__(self, filename):
        """Dummy sound object to use if files cannot be found

        Args:
            filename (str): The would-be path to the file, for debugging."""

        self.fn = filename

    def play(self, *args, **kwargs):
        """Dummy sound playback, prints debug info"""
        print(self.fn, "dummy play,\a", *args, **kwargs)

    def stop(self, *args, **kwargs):
        """Dummy sound playback stop, prints debug info"""
        print(self.fn, "dummy stop,\a", *args, **kwargs)


for sn, sf in SOUND_FILES.items():
    fullpath = os.path.join(PATH, sf)
    try:
        sounds[sn] = pygame.mixer.Sound(fullpath)
    except FileNotFoundError:
        print(os.path.join(PATH, fullpath), "not found. Using dummy.")
        sounds[sn] = DummySound(os.path.join(PATH, fullpath))

try:
    pygame.mixer.music.load(os.path.join(PATH, THEME_FILE))
    MUSIC_LOADED = True
except pygame.error:
    print(os.path.join(PATH, THEME_FILE), "not found. Disabling theme music.")
    MUSIC_LOADED = False

# Set up display
ICON_FILE = "lightcycle_icon.png"

DISPLAY = pygame.display.set_mode(DISP_SIZE)
pygame.display.set_caption("Lightcycle")

try:
    pygame.display.set_icon(pygame.image.load(os.path.join(PATH, ICON_FILE)))
except FileNotFoundError:
    print(os.path.join(PATH, ICON_FILE), "not found. Going without icon.")

pygame.display.toggle_fullscreen()
pygame.mouse.set_visible(False)


fps_clock = pygame.time.Clock()  # Create FPS clock


class Bike:
    """Abstract Bike class with common methods"""
    def __init__(self):
        """Abstract Bike class with common methods"""
        raise NotImplementedError("this is an abstract object.")

    def setup(self, startpos, facing, wall):
        """Method for derived class to call and setup common attributes.

        Args:
            startpos (list): Bike starting position.
            facing (int): Initial facing direction, as index of VELOCITIES.
            wall (str): String to use on game board to mark our wall."""

        self.pos = startpos.copy()  # Initialize position
        self.oldpos = self.pos.copy()  # Initialize past position
        self.facing = facing  # Initialize facing direction
        self.wall = wall  # Set our wall string (never changes, absolute?)
        self.pixturns = [self.pixpos]  # Log of turns in pixel coordinates for track drawer. Starts with our first position

    def pass_stuff(self, game, other_bike):
        """Method for Game to call and pass stuff to us.

        Args:
            game (Game): The game object.
            other_bike (Bike): The other bike on the board."""

        self.game = game
        self.other_bike = other_bike

    def move(self):
        """Move if we are not dead, otherwise return without moving"""
        if self.status != ALIVE:
            return

        self.oldpos = self.pos[:]  # Mark our old position

        # Move forward
        self.pos = self.add_vecs(self.pos, VELOCITIES[self.facing])

        self.game.board[self.oldpos[0]][self.oldpos[1]] = self.wall  # Place a wall behind us

    def add_vecs(self, p1, p2):
        """Add a pair of 2 dimensional vectors

        Args:
            p1 (iter): The X and Y coordinates of the first vector.
            p2 (iter): The X and Y coordinates of the second vector.

        Returns:
            sum (list): The summed X and Y coordinates, respectively."""

        return [p1[0] + p2[0], p1[1] + p2[1]]

    def check_status(self, pos=None, otbpos=None, board=None):
        """Check the status of a bike at pos

        Args:
            pos (list): Position to check at.
                Defaults to real current pos.
            otbpos (list): Position of other bike.
                Defaults to real other bike current pos.
            board (list): Map of current walls on board.
                Defaults to real current game board.

        Returns:
            status (str): ALIVE, TIED, or CRASHED. Note, TIED is only
                returned here for bike-bike collisions. If they both hit a
                wall, CRASHED is still returned.
        """

        # Default to actual values if arguments not passed
        if not pos:
            pos = self.pos
        if not otbpos:
            otbpos = self.other_bike.pos
        if not board:
            board = self.game.board

        # The status checking logic
        if not 0 <= pos[0] <= GRID_WIDTH - 1:  # Death if we pass out of grid's x bounds
            return CRASHED
        if not 0 <= pos[1] <= GRID_HEIGHT - 1:  # Death if we pass out of grid's y bounds
            return CRASHED
        if board[pos[0]][pos[1]][:] in (GOLD_WALL, BLUE_WALL):  # Death if we hit a wall
            return CRASHED
        if pos == otbpos:  # Tie death if the bikes collide
            return TIED

        return ALIVE

    @property
    def pixpos(self):
        """The position of the bike in screen pixels"""
        return (
            (self.pos[0] + 1) * GRID_PIX_SIZE,
            (self.pos[1] + 1) * GRID_PIX_SIZE,
            )

    @property
    def oldpixpos(self):
        """The last position of the bike in screen pixels"""
        return (
            (self.oldpos[0] + 1) * GRID_PIX_SIZE,
            (self.oldpos[1] + 1) * GRID_PIX_SIZE,
            )

    @property
    def status(self):
        """Convenience property: calls self.check_status()"""
        return self.check_status()


class PlayerBike(Bike):
    """Bike controlled by player"""

    def __init__(self, keys, startpos, facing, wall):
        """Bike controlled by player

        Args:
            keys (tuple): Control keys, ordered same as VELOCITIES.
            startpos (list): Bike starting position.
            facing (int): Initial facing direction, as index of VELOCITIES.
            wall (str): String to use on game board to mark our wall."""

        self.keys = keys  # Our control keys
        self.setup(startpos, facing, wall)  # Initialize our start position, facing direction, and wall string.

    def step(self, events):
        """Step the bike forward, if it is alive.

        Args:
            events (iter): Pygame events to act on."""

        # Mark our original direction as the new command, so the last keypress
        # in the event list will replace it, or it will be left as is
        new_command = self.facing * 1

        for e in events:
            # If a control key for this bike was pressed...
            if e.type == KEYDOWN and e.key in self.keys:
                # Our keyset is in the same order as VELOCITIES
                # Direction commands are an index for both
                new_command = self.keys.index(e.key)

        # If we aren't already going this direction and we wouldn't be making a U-turn...
        if new_command not in (self.facing, OPPOSING[self.facing]):
            self.facing = new_command  # Change our facing direction
            sounds["turn"].play()  # Play sound
            self.pixturns.append(self.pixpos)  # Log the turn

        # Move forward one step on the board
        # (does nothing if the bike is dead)
        self.move()


class ComputerBike(Bike):
    """Bike controlled by algorithm."""
    def __init__(self, startpos, facing, wall):
        """Bike controlled by algorithm.

        Args:
            startpos (list): Bike starting position.
            facing (int): Initial facing direction, as index of VELOCITIES.
            wall (str): String to use on game board to mark our wall."""

        # Initialize our start position, facing direction, and wall string.
        self.setup(startpos, facing, wall)

    def step(self, events):
        """Step the bike forward, if it is alive.

        Args:
            events (iter): Pygame events to act on."""

        # Setup list of possible directions from here (including straight forward)
        possible = list(VELOCITIES)
        possible.pop(OPPOSING[self.facing])  # We can't make a U-turn

        ratings = []  # List of ratings for each direction
        for pv in possible:  # For each possible direction...
            virt_pos = self.pos.copy()  # Create a virtual version of this bike to wind forward time
            virt_otbpos = self.other_bike.pos.copy()  # Create a virtual other bike to wind forward time

            # Create a virtual board to wind forward time
            virt_board = []
            # Coby the game board, row by row (neccesary because we need a shallow copy)
            for gbr in self.game.board:
                virt_board.append(gbr.copy())

            step_count = 1  # Marker for the distance this move has been projected forward.

            # Continue checking this move until someone dies
            # Note, we use our own check_status method for both bikes, because
            # We would die no matter which color wall we hit.
            while (we_alive := self.check_status(virt_pos, virt_otbpos, virt_board) == ALIVE) and\
                    (they_alive := self.check_status(virt_otbpos, virt_pos, virt_board) == ALIVE):

                virt_board[virt_pos[0]][virt_pos[1]] = self.wall  # Mark a wall behind virtual us
                virt_board[virt_otbpos[0]][virt_otbpos[1]] = self.other_bike.wall  # Mark a wall behind virtual other bike
                virt_pos = self.add_vecs(virt_pos, pv)  # Move virtual us forward
                virt_otbpos = self.add_vecs(virt_otbpos, VELOCITIES[self.other_bike.facing])  # Move virtual other bike forward
                step_count += 1  # Increase marker for projection diatance

            # Rate each move based on how close an effect will happen.
            # 2 * RATING_RES is best, 0 is worst.

            # We died, so give negative rating
            if not we_alive:
                ratings.append(int(RATING_RES - RATING_RES / step_count + 0.5))

            # Other bike died, so give positive rating
            elif not they_alive:
                ratings.append(int(RATING_RES + RATING_RES / step_count + 0.5))

            # Both bikes died (a tie), so give a neutral rating
            else:
                ratings.append(RATING_RES)

        # Pick first direction of those that have the highest rating
        new_facing = VELOCITIES.index(possible[ratings.index(max(ratings))])

        # Check if we have changed direction based on above, and if so do turn stuff
        # TODO: This could maybe be a property
        if self.facing != new_facing:
            self.facing = new_facing  # Update facing
            sounds["turn"].play()  # Play sound
            self.pixturns.append(self.pixpos)  # Log the turn

        self.move()  # Move one step forward


class Game:
    """Repeating game with start screen."""

    def __init__(self):
        """Repeating game with start screen."""

        # Our current mode. 0 is PvP, 1 is gold P vs blue C, 2 is blue P vs gold C
        self.mode = 0

        while True:  # Continue creating rounds forever
            self.wait_for_start()  # Show the round start and setup screen

            # Bike selection from self.mode
            if self.mode in (0, 1):  # If mode is either PvP or gold P...
                self.gold_bike = PlayerBike(GOLD_BIKE_KEYS, GOLD_BIKE_STARTPOS, GOLD_BIKE_FACING, GOLD_WALL)  # Create new player gold bike
            if self.mode in (0, 2):  # If mode is either PvP or blue P...
                self.blue_bike = PlayerBike(BLUE_BIKE_KEYS, BLUE_BIKE_STARTPOS, BLUE_BIKE_FACING, BLUE_WALL)  # Create new player blue bike

            if self.mode == 1:  # If mode is blue C
                self.blue_bike = ComputerBike(BLUE_BIKE_STARTPOS, BLUE_BIKE_FACING, BLUE_WALL)  # Create new computer blue bike
            elif self.mode == 2:  # If mode is gold C
                self.gold_bike = ComputerBike(GOLD_BIKE_STARTPOS, GOLD_BIKE_FACING, GOLD_WALL)  # Create new computer gold bike

            # Create board (map of what is walled and what is not)
            self.board = [[" "] * GRID_HEIGHT for _ in range(GRID_WIDTH)]

            self.game_running = True  # Control variable for game loop

            # Pass self and the other bike to each bike
            self.gold_bike.pass_stuff(self, self.blue_bike)
            self.blue_bike.pass_stuff(self, self.gold_bike)

            self.mainloop()  # Start game loop

    def mainloop(self):
        """Game mainloop"""
        sounds["start"].play()  # Gentlemen, start your engine sounds!
        self.countdown_to_start()  # Countdown to start

        sounds["running"].play(-1)  # Start bikes running sound

        # Actual loop
        while self.game_running:
            events = pygame.event.get()  # Get pygame events
            self.process_events(events)  # Process events applicable to the Game object
            self.gold_bike.step(events)  # Step gold bike, handing events
            self.blue_bike.step(events)  # Step blue bike, handing events

            if self.check_winner():  # Check for a win or tie
                self.game_running=False  # Stop the game loop

            self.draw_out_step()  # Play through time step animated graphics

        sounds["death"].play()  # Play bike death sound
        sounds["running"].stop()  # Stop bike running sound
        time.sleep(DECLARE_DELAY)  # Wait a bit before declaring the winner
        pygame.event.get()  # Clear pygame events so we don't accidentally skip the winner declaration
        self.declare_winner()  # Once the game ends, declare a winner

    def wait_for_start(self):
        """Show game start screen and wait for start key"""
        if MUSIC_LOADED:  # Start theme music if it loaded properly
            pygame.mixer.music.play(-1)

        # Loop for mode switching until start key is pressed
        waiting = True
        while waiting:
            self.draw_start_screen()
            events = pygame.event.get()
            self.process_events(events)  # Process universally effective events

            # Look for keypresses
            for e in events:
                if e.type == KEYDOWN:
                    # cycle through modes
                    if e.key == MODECHANGE_KEY:
                        self.mode += 1
                        if self.mode > MODES - 1:
                            self.mode = 0

                    # Time to start, so exit the setup screen loop
                    elif e.key == START_KEY:
                        waiting = False

            pygame.display.flip()  # Update the screen
            fps_clock.tick(FPS)

        # On loop exit, stop theme music if it loaded properly
        if MUSIC_LOADED:
            pygame.mixer.music.stop()

    def draw_grid(self):
        """Draw the grid"""
        DISPLAY.fill(BACKGROUND_COLOR)  # Fill the display, blanking it

        # Draw vertical lines
        for gx in range(GRID_WIDTH):
            pygame.draw.line(
                DISPLAY,
                GRID_COLOR,
                ((gx + 1) * GRID_PIX_SIZE, 0),
                ((gx + 1) * GRID_PIX_SIZE, DISP_SIZE[1]),
                )

        # Draw horizontal lines
        for gy in range(GRID_HEIGHT):
            pygame.draw.line(
                DISPLAY,
                GRID_COLOR,
                (0, (gy + 1) * GRID_PIX_SIZE),
                (DISP_SIZE[0], (gy + 1) * GRID_PIX_SIZE),
                )

    def draw_bikes_at_current(self):
        """Draw bikes at their current actual positions"""
        self.draw_bikes(self.gold_bike.pixpos, self.blue_bike.pixpos)

    def draw_bikes(self, gbp, bbp):
        """Draw the two bikes at the given pixel positions

        Args:
            gbp (iter): The X and Y pixel coordinates of the gold bike.
            bbp (iter): The X and Y pixel coordinates of the blue bike."""

        self.draw_single_bike(gbp[0], gbp[1], GOLD_COLOR)
        self.draw_single_bike(bbp[0], bbp[1], BLUE_COLOR)

    def draw_start_screen(self):
        """Draw the start screen"""
        self.draw_grid()  # The game grid serves as a background
        DISPLAY.blit(TITLE_TEXT, TITLE_TEXT_POS)
        DISPLAY.blit(PRESS_START_TEXT, START_TEXT_POS)
        mode_text = MODE_TEXTS[self.mode]  # Get appropriate mode text
        DISPLAY.blit(mode_text, MODE_TEXTS_POSS[self.mode])
        DISPLAY.blit(MODECHANGE_TEXT, MODECHANGE_TEXT_POS)

    def center_text(self, t):
        """Return position to render text so it is centered on the screen

        Args:
            t (pygame.Surface): The text surface to center"""

        return (
            int(DISP_SIZE[0] / 2 - t.get_width() / 2 + 0.5),
            int(DISP_SIZE[1] / 2 - t.get_height() / 2 + 0.5),
            )

    def wait_for_key(self, k=None):
        """Wait for a specific or any key to be pressed,
        updating the display without changes as we do.

        Args:
            k (str): The PyGame key identifier.
                Defaults to None, wait for any key."""

        while True:
            events = pygame.event.get()
            pygame.display.flip()
            # Process events for anything applicable to the Game object
            self.process_events(events)

            # Go through the events and return if the selected key is pressed.
            for e in events:
                if e.type == KEYDOWN and k in (None, e.key):
                    return

            fps_clock.tick(FPS)

    def countdown_to_start(self):
        """Show countdown to game start"""
        for i in range(COUNTDOWN_TIME, 0, -1):  # Loop through each second
            # Draw the grid and the bikes.
            # TODO: Using this pair often. Create method?
            self.draw_grid()
            self.draw_bikes_at_current()

            # Create and render time text
            t = LARGE_FONT.render(str(i), False, THECOLORS["white"])
            DISPLAY.blit(t, self.center_text(t))

            # Count one second for game start
            pygame.display.flip()
            time.sleep(1)
            self.process_events(pygame.event.get())

    def process_events(self, events):
        """Process pygame events applicable to the Game object as a whole.

        Args:
            events (iter): Pygame events to act on."""

        for e in events:
            # Check for user quit (the X button or escape key)
            if e.type == QUIT or (e.type == KEYDOWN and e.key == K_ESCAPE):
                pygame.quit()
                quit()

    def draw_out_step(self):
        """Draw out animation of bikes moving from previous position to
        their current position"""

        # Get bike velocities
        gbv = VELOCITIES[self.gold_bike.facing]
        bbv = VELOCITIES[self.blue_bike.facing]

        # Get old bike pixel positions
        dgbp = self.gold_bike.oldpixpos
        dbbp = self.blue_bike.oldpixpos

        # Step animation anong bikes' trajectories
        # (which will not have changed since the bikes' direction changer is
        # before their moving system in their step method)
        for _ in range(0, GRID_PIX_SIZE, BIKE_PIX_SPEED):
            self.draw_grid()  # Draw the grid

            # Move each pixel position forward one animation step
            dgbp = (dgbp[0] + BIKE_PIX_SPEED * gbv[0], dgbp[1] + BIKE_PIX_SPEED * gbv[1])
            dbbp = (dbbp[0] + BIKE_PIX_SPEED * bbv[0], dbbp[1] + BIKE_PIX_SPEED * bbv[1])

            self.draw_tracks(dgbp, dbbp)  # Draw tracks up to current animated position
            self.draw_bikes(dgbp, dbbp)  # Draw bikes at current animated position

            pygame.display.flip()
            fps_clock.tick(FPS)

        # Finish the animation by drawing all graphic objects at the
        # real positions they arrived at
        self.draw_grid()
        self.draw_tracks()
        self.draw_bikes_at_current()

        fps_clock.tick(FPS)

    def check_winner(self):
        """Check both bikes to see if there is a win or a tie.

        Returns:
            result (None | str): None, TIED, or the winning bike's wall string.
        """

        # Both bikes still alive, so game continues
        if self.gold_bike.status == self.blue_bike.status == ALIVE:
            return None

        # Bikes collided, tie
        if TIED in (self.gold_bike.status, self.blue_bike.status):
            return TIED

        # Bikes crashed at the same time, tie
        if self.blue_bike.status == self.gold_bike.status == CRASHED:
            return TIED

        # Gold bike is alive but blue is not, gold wins
        if self.blue_bike.status == CRASHED and self.gold_bike.status == ALIVE:
            return GOLD_WALL

        # Blue bike is alive but gold is not, blue wins
        if self.gold_bike.status == CRASHED and self.blue_bike.status == ALIVE:
            return BLUE_WALL

    def draw_tracks(self, gbp=None, bbp=None):
        """Draw the bikes' tracks.

        Args:
            gbp (iter): The X and Y pixel coordinates of the gold bike.
                Defaults to real current position.
            bbp (iter): The X and Y pixel coordinates of the blue bike.
                Defaults to real current position."""

        # Default to current bike positions if none were passed
        if not gbp:
            gbp = self.gold_bike.pixpos
        if not bbp:
            bbp = self.blue_bike.pixpos

        # Use the bikes' pixel coordinate list of their turns to draw out tracks
        # (Thank You LORD for pygame.draw.lines!)

        pygame.draw.lines(  # Gold bike walls
            DISPLAY,
            GOLD_COLOR,
            False,
            self.gold_bike.pixturns + [gbp],
            WALL_WIDTH,
            )

        pygame.draw.lines(  # Blue bike walls
            DISPLAY,
            BLUE_COLOR,
            False,
            self.blue_bike.pixturns + [bbp],
            WALL_WIDTH,
            )

        # Draw circles at corners and wall start to give smooth appearance
        for turn in self.gold_bike.pixturns:
            pygame.draw.circle(DISPLAY, GOLD_COLOR, turn, TURN_RADIUS)
        for turn in self.blue_bike.pixturns:
            pygame.draw.circle(DISPLAY, BLUE_COLOR, turn, TURN_RADIUS)

    def draw_single_bike(self, x, y, color):
        """Draw a single bike graphic

        Args:
            x (int): The X pixel coordinate of the bike.
            y (int): The Y pixel coordinate of the bike.
            color (iter): The four element RGBA color the bike is."""

        pygame.draw.circle(DISPLAY, color, (x, y), BIKE_RADIUS)  # Bike's colored center
        pygame.draw.circle(DISPLAY, BIKE_RIM_COLOR, (x, y), BIKE_RADIUS, BIKE_RIM)  # Bike's rim

    def declare_winner(self):
        """Declare the game winner, then wait for any key press"""
        # TODO: possibly add markers for each dead bike
        status = self.check_winner()  # Check who won
        text = WINNER_TEXTS[status]  # Get winner text based on status
        DISPLAY.blit(text, self.center_text(text))
        self.wait_for_key()  # Wait for any key press

Game()
# Solo Deo Gloria!
