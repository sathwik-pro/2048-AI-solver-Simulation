import pygame # For creating the game GUI
import numpy as np
import time
from solver import * #importing the solver functions


# Pygame visual setup (i.e. intializing all the parameters needed)
tile_size = 100
tile_margin = 10
board_size = 4
width = tile_size * board_size + tile_margin * (board_size + 1)
height = width#since the board is a square
font_size = 36#for visible numbers
backgroud_color = (187, 173, 160)
number_colors = { #colors for each number
    0: (205, 193, 180),
    2: (238, 228, 218),
    4: (237, 224, 200),
    8: (242, 177, 121),
    16: (245, 149, 99),
    32: (246, 124, 95),
    64: (246, 94, 59),
    128: (237, 207, 114),
    256: (237, 204, 97),
    512: (237, 200, 80),
    1024: (237, 197, 63),
    2048: (237, 194, 46),
}
font_color = (119, 110, 101)

pygame.init()#intailizing the pygame interface
screen = pygame.display.set_mode((width, height))# creating a screen for simulation
pygame.display.set_caption("2048 AI Simulation") 
font = pygame.font.SysFont("arial", font_size, bold=True) #craeating a font 

#this is th efnction used to draw the board and tiles at each step of the game
def draw_board(board):
    screen.fill(backgroud_color)#first we have to fill the screen with bg color
    for i in range(board_size):
        for j in range(board_size):
            value = board[i][j]
            rect_x = tile_margin + j * (tile_size + tile_margin)#drawing the tiles
            rect_y = tile_margin + i * (tile_size + tile_margin)
            pygame.draw.rect(screen, number_colors.get(value, (60, 58, 50)), (rect_x, rect_y, tile_size, tile_size))
            if value != 0:
                text_surface = font.render(str(value), True, font_color)
                text_rect = text_surface.get_rect(center=(rect_x + tile_size / 2, rect_y + tile_size / 2))
                screen.blit(text_surface, text_rect)
    pygame.display.flip()#updating the screen with new confirguration

#this is the thst return the new board configuration at each step
def run_ai_simulation():
    game = Game2048()
    clock = pygame.time.Clock()
    delay = 200  # milliseconds between moves
 
    run = True
    while run:
        draw_board(game.board)
        pygame.display.set_caption(f"2048 AI | Moves: {game.move_count} | Max Tile: {np.max(game.board)}")#displayin the move no. and max tile.

        pygame.time.wait(delay) # slight delay for readability of the board

        if not game.is_move_possible(game.board):#if there is no move possible
            print("Game Over!")
            run = False
            continue
        #is there exists a 2048 tile then exit the game
        if 2048 in game.board:
            print("Reached 2048 tile!")
            break
        best_move,best_value = get_best_move(game)  #evaluting the best move   
        
        #if best move exist 
        if best_move:
            func = getattr(game, f"move_{best_move}")
            new_board, _ = func(game.board)
            game.board = new_board#updating the board with new one
            game.add_random_tile()
            game.move_count += 1#incrementing the moves variables
       #if close button in preesed
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

        clock.tick(60)# for fps control

    draw_board(game.board)#draw the new board
    pygame.time.wait(300)
    pygame.quit()

run_ai_simulation()#running the simulation
