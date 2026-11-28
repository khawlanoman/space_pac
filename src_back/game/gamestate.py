from .constants import (Ghost_state,
                        Ghost_type,
                        Game_status,
                        Directions,
                        Opposite)
from .player import PlayerState
from .ghost import GhostState
from ..models import Game_config
import random
from random import randint
from ..maze_loader import loader
from typing import List, Tuple, Any


class Game_state:
    """Represents the current state of the game,
    managing all game data and entities, including
    the maze, player, ghosts, score, lives, and game status."""
    def __init__(self, maze: list[list[int]], width: int,
                 height: int, pacgums: set[tuple[int, int]],
                 super_pacgums: List[Tuple[int, int]], player: PlayerState,
                 ghosts: list[GhostState], score: int,
                 level: int, timer: float, game_status: Game_status,
                 cheat_mode: bool, cheats: dict[str, bool],
                 config: Game_config, highscores: list[dict]) -> None:

        self.width = width
        self.height = height
        self.pacgums = pacgums
        self.super_pacgums = super_pacgums
        self.player = player
        self.ghosts = ghosts
        self.score = score
        self.level = level
        self.timer = timer
        self.game_status = game_status
        self.cheat_mode = cheat_mode
        self.cheats = cheats
        self.config = config
        self.highscores = highscores
        self.maze = maze

    def initialize_level(self) -> None:
        """ this function  for  initialization
        all the data we need  to use """
        exclude_po: List[Any] = []
        player_position = loader.get_center_position(self.maze,
                                                     self.width,
                                                     self.height)

        ghosts_position = loader.place_ghosts(self.width, self.height)

        super_pacgums = loader.place_super_pacgums(self.width, self.height)

        exclude_po.extend(player_position)
        exclude_po.extend(ghosts_position)
        exclude_po.extend(super_pacgums)
        ghost_freaid = 3.0
        if self.level == 0:
            level_seed = self.config.seed
        else:
            level_seed = randint(1, 100)

        self.pacgums = loader.place_pacgums(self.maze, self.config.pacgum,
                                            exclude_po, level_seed)
        self.super_pacgums = loader.place_super_pacgums(self.width,
                                                        self.height)
        self.player = PlayerState(player_position[0], player_position[1],
                                  Directions.RIGHT, None,
                                  self.config.lives, self.score)

        blinky_ghost = GhostState(ghosts_position[0][0], ghosts_position[0][1],
                                  Directions.RIGHT, Ghost_type.BLINKY,
                                  Ghost_state.CHASE, ghosts_position[0],
                                  ghost_freaid)
        plinky_ghost = GhostState(ghosts_position[1][0], ghosts_position[1][1],
                                  Directions.LEFT, Ghost_type.PINKY,
                                  Ghost_state.CHASE, ghosts_position[1],
                                  ghost_freaid)
        inky_ghost = GhostState(ghosts_position[2][0], ghosts_position[2][1],
                                Directions.RIGHT, Ghost_type.INKY,
                                Ghost_state.CHASE, ghosts_position[2],
                                ghost_freaid)
        clyde_ghost = GhostState(ghosts_position[3][0], ghosts_position[3][1],
                                 Directions.LEFT, Ghost_type.CLYDE,
                                 Ghost_state.CHASE, ghosts_position[3],
                                 ghost_freaid)
        self.ghosts = [blinky_ghost, plinky_ghost, inky_ghost, clyde_ghost]
        self.timer = self.config.level_max_time
        self.game_status = Game_status.PLAYING

    def all_data_to_dict(self) -> dict:
        """ this function is add  all data we need it  to dict """
        result_dict = {"maze": self.maze,
                       "width": self.width,
                       "height": self.height,
                       "player": self.player.player_dict(),
                       "ghosts": [ghost.ghosts_dict()
                                  for ghost in self.ghosts],
                       "pacgums": list(self.pacgums),
                       "super_pacgums": list(self.super_pacgums),
                       "score": self.score,
                       "level": self.level,
                       "timer": self.timer,
                       "game_status": self.game_status.value,
                       "cheat_mode": self.cheat_mode,
                       "cheats": self.cheats,
                       "highscores": self.highscores}
        return result_dict

    def handle_input(self, direct: str) -> None:
        """ this function is handel the input
        key by convert it to enum value  """
        if direct == "up":
            self.player.next_direction = Directions.UP
        elif direct == "down":
            self.player.next_direction = Directions.DOWN
        elif direct == "left":
            self.player.next_direction = Directions.LEFT
        elif direct == "right":
            self.player.next_direction = Directions.RIGHT

    def update_timers(self, tm: float) -> None:
        """ this method is for count time of
        power of player and the time of level"""
        self.timer -= tm
        if self.timer <= 0.0:
            self.timer = 0.0

        if self.player.is_power:
            self.player.power_time -= tm
            if self.player.power_time <= 0.0:
                self.player.is_power = False
                self.player.power_time = 0.0

    def move_player(self, dt: float) -> None:
        """ this methode is moves the player
        in the current direction if there is no wall """
        tile_x = round(self.player.x)
        tile_y = round(self.player.y)

        center = (abs(self.player.x - tile_x) < 0.1
                  and abs(self.player.y - tile_y) < 0.1)
        if center:
            if self.player.next_direction:
                if loader.can_move(self.maze, tile_x,
                                   tile_y,
                                   self.player.next_direction):
                    self.player.direction = self.player.next_direction
                    self.player.next_direction = None
            if not loader.can_move(self.maze, tile_x, tile_y,
                                   self.player.direction):
                return
        direction = self.player.direction
        dx, dy = direction.value[:2] if direction is not None else (0, 0)
        target_x = tile_x + dx
        target_y = tile_y + dy
        distance = self.player.speed * dt
        if dx > 0:
            self.player.x = min(self.player.x + distance, target_x)
        elif dx < 0:
            self.player.x = max(self.player.x - distance, target_x)
        if dy > 0:
            self.player.y = min(self.player.y + distance, target_y)
        elif dy < 0:
            self.player.y = max(self.player.y - distance, target_y)

    def check_pacgum_at_player(self) -> None:
        """this function is check the position
        of pacman and super_pacgums,pacgums,
        if pacman and one of them in the same
        position  remove it from the list of super_pacgums or
        pacgums and add the points to score
        """
        player_x = round(self.player.x)
        player_y = round(self.player.y)

        if (player_x, player_y) in self.pacgums:
            self.pacgums.remove((player_x, player_y))
            self.score += self.config.points_per_pacgum

        if (player_x, player_y) in self.super_pacgums:
            self.super_pacgums.remove((player_x, player_y))

            for ghost in self.ghosts:
                if ghost.state in (Ghost_state.CHASE, Ghost_state.FRIGHTENED):
                    ghost.state = Ghost_state.FRIGHTENED
                    ghost.ghost_freaid += 7.0
            self.score += self.config.points_per_super_pacgum

    def rest_player(self) -> None:
        """  this function is for decrement
        player live if  not in power mode ,
        and back the player and  ghosts in
        ther first position """
        self.player.lives -= 1

        if self.player.lives <= 0:
            self.game_status = Game_status.GAME_OVER
            return

        player_position = loader.get_center_position(self.maze,
                                                     self.width,
                                                     self.height)
        ghosts_position = loader.place_ghosts(self.width,
                                              self.height)

        self.player.x, self.player.y = player_position

        for ghost in self.ghosts:
            if ghost.ghost_type == Ghost_type.BLINKY:
                ghost.x, ghost.y = ghosts_position[0][0], ghosts_position[0][1]
            elif ghost.ghost_type == Ghost_type.PINKY:
                ghost.x, ghost.y = ghosts_position[1][0], ghosts_position[1][1]
            elif ghost.ghost_type == Ghost_type.INKY:
                ghost.x, ghost.y = ghosts_position[2][0], ghosts_position[2][1]
            elif ghost.ghost_type == Ghost_type.CLYDE:
                ghost.x, ghost.y = ghosts_position[3][0], ghosts_position[3][1]

    def check_ghost_collision(self) -> None:
        """ this function is for check position
        of ghost  and change it state """
        for ghost in self.ghosts:

            distance = (abs(ghost.x - self.player.x)
                        + abs(ghost.y - self.player.y))

            if distance > 0.5:
                continue

            if ghost.state == Ghost_state.EATEN:
                ghost.state = Ghost_state.WAITING
                ghost.time_sleep = 10.0
                continue

            elif ghost.state == Ghost_state.WAITING:
                continue

            elif ghost.state == Ghost_state.FRIGHTENED:
                ghost.state = Ghost_state.EATEN
                ghost.respawn_time = 6.0
                ghost.time_sleep = 8.0
            else:
                if self.cheats.get("invincible"):
                    continue
                self.rest_player()
                break

    def update_ghosts_time(self, time: float) -> None:
        """ this function is for  update the time
        of freaid ghost and respawn time of ghost """
        for ghost in self.ghosts:
            if ghost.state == Ghost_state.FRIGHTENED:
                ghost.ghost_freaid -= time
                if ghost.ghost_freaid <= 0:
                    ghost.ghost_freaid = 0.0
                    ghost.state = Ghost_state.CHASE
            elif ghost.state == Ghost_state.EATEN:
                ghost.respawn_time -= time
                if ghost.respawn_time <= 0:
                    ghost.respawn_time = 0.0
                    ghost.state = Ghost_state.WAITING
            elif ghost.state == Ghost_state.WAITING:
                ghost.time_sleep -= time
                if ghost.time_sleep <= 0:
                    ghost.time_sleep = 0.0
                    ghost.state = Ghost_state.CHASE

    def check_ghost(self, ghost: GhostState) -> Tuple[float, float]:
        """this method is for initializing each ghost  position """
        ghosts_position = loader.place_ghosts(self.width, self.height)

        if ghost.ghost_type == Ghost_type.BLINKY:
            ghost.x, ghost.y = ghosts_position[0][0], ghosts_position[0][1]
        elif ghost.ghost_type == Ghost_type.PINKY:
            ghost.x, ghost.y = ghosts_position[1][0], ghosts_position[1][1]
        elif ghost.ghost_type == Ghost_type.INKY:
            ghost.x, ghost.y = ghosts_position[2][0], ghosts_position[2][1]
        elif ghost.ghost_type == Ghost_type.CLYDE:
            ghost.x, ghost.y = ghosts_position[3][0], ghosts_position[3][1]
        return (ghost.x, ghost.y)

    def check_level_complete(self) -> None:
        """ this method is for check if the level complete"""
        if len(self.pacgums) == 0:
            self.level += 1
            current_lives = self.player.lives
            self.initialize_level()
            self.player.lives = current_lives
            if self.level > len(self.config.levels):
                self.game_status = Game_status.VICTORY

    def switch_pause(self) -> None:
        """ this method is for pause the game or start play"""
        if self.game_status == Game_status.PLAYING:
            self.game_status = Game_status.PAUSED
        elif self.game_status == Game_status.PAUSED:
            self.game_status = Game_status.PLAYING

    def cheat_skip_level(self) -> None:
        """this method is for  cheat mode 1 skip the levels"""
        self.level += 1
        current_lives = self.player.lives
        self.initialize_level()
        self.player.lives = current_lives
        if self.level > len(self.config.levels):
            self.game_status = Game_status.VICTORY

    def cheat_add_lives(self) -> None:
        """this method is for add lives to the player"""
        self.player.lives += 1

    def move_ghosts(self, dt: float) -> None:
        """ this method is for move the ghosts  to follow the player"""
        target_x = self.player.x
        target_y = self.player.y

        for ghost in self.ghosts:
            ghost_x = round(ghost.x)
            ghost_y = round(ghost.y)

            if ghost.state == Ghost_state.EATEN:
                ghost.x, ghost.y = ghost.my_corner
                self.score += self.config.points_per_ghost

                ghost.state = Ghost_state.WAITING

            if ghost.state == Ghost_state.WAITING:
                continue
            center = (abs(ghost.x - ghost_x) < 0.1
                      and abs(ghost.y - ghost_y) < 0.1)

            if center and ghost.last_tile != (ghost_x, ghost_y):
                ghost.last_tile = (ghost_x, ghost_y)

                if ghost.state == Ghost_state.CHASE:
                    all_directions: List[str] = []
                    for d in Directions:
                        if loader.can_move(self.maze, ghost_x, ghost_y, d):
                            all_directions.append(d.name)

                    oppesite = Directions[Opposite[ghost.direction.name].value]

                    if ((oppesite.name in all_directions)
                       and (len(all_directions) > 1)):
                        all_directions.remove(oppesite.name)

                    distance_direct = {}
                    for dire in all_directions:

                        direct = Directions[dire]
                        dx, dy = direct.value[:2]
                        nextp_x, nextp_y = ((dx + ghost_x), (dy + ghost_y))
                        distance = (abs(target_x - nextp_x)
                                    + abs(target_y - nextp_y))
                        distance_direct[dire] = distance

                    keys = []
                    min_distance = min(distance_direct.values())
                    for k, v in distance_direct.items():
                        if v == min_distance:
                            keys.append(k)
                            break
                    ghost.direction = Directions[keys[0]]

                if ghost.state == Ghost_state.FRIGHTENED:
                    all_directions = []
                    for i in Directions:
                        if loader.can_move(self.maze, ghost_x, ghost_y, i):
                            all_directions.append(i.name)
                    oppesite = Directions[Opposite[ghost.direction.name].value]
                    if ((oppesite.name in all_directions)
                       and (len(all_directions) > 1)):
                        all_directions.remove(oppesite.name)
                    ghost.direction = Directions[random.choice(all_directions)]

            dx, dy = ghost.direction.value[:2]
            next_x = ghost_x + dx
            next_y = ghost_y + dy
            distance = ghost.speed * dt

            if dx > 0:
                ghost.x = min(ghost.x + distance, next_x)
            elif dx < 0:
                ghost.x = max(ghost.x - distance, next_x)
            if dy > 0:
                ghost.y = min(ghost.y + distance, next_y)
            elif dy < 0:
                ghost.y = max(ghost.y - distance, next_y)
