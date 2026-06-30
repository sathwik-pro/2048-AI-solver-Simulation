# Importing necessary libraries

import numpy as np #numerical operations and board representation
import random  # For random tile generation and choices
import sys     # For modifying recursion depth
import time

# Increase recursion limit to allow deeper expectimax search
sys.setrecursionlimit(3000)
#building the game 
class Game2048:
    #intializing the game class
    def __init__(self):
        #representing the game board as numpy array
        self.board = np.zeros((4, 4), dtype=int)
        #initailizing the no. of moves
        self.move_count = 0
        # Starting the game by adding two random tiles
        self.add_random_tile()
        self.add_random_tile()
    # this is the function which is used to add the random tiles
    def add_random_tile(self):
        empty_cells = list(zip(*np.where(self.board == 0))) # zip is used combine multiple iterables
        if empty_cells:# checking for empty tiles
            i, j = random.choice(empty_cells)
            self.board[i, j] = 4 if random.random() < 0.1 else 2 # the probability of spawning a 4 is far less than that of 2

    #this function operates when the best move possible is left and it changes the board accordingly
    def move_left(self, board):
        #creating a empty boeard withh same dimensions
        new_board = np.zeros_like(board)
        score = 0 # intializing the score
        for i in range(4):
            row = board[i, :]
            row = row[row != 0]
            new_row = []
            j = 0
            while j < len(row):
                if j < len(row) - 1 and row[j] == row[j + 1]:#if two adj tiles of same value in the move directon are found
                    new_val = row[j] * 2
                    new_row.append(new_val)
                    score += new_val #adding the values of two tiles into the score
                    j += 2
                else:
                    new_row.append(row[j])
                    j += 1
            new_board[i, :len(new_row)] = new_row #droping all the new noard data into the new_board variable
        return new_board, score
    
   #this function operates when the best move possible is right and it changes the board accordingly
    def move_right(self, board):
        reversed_board = np.fliplr(board)
        new_board, score = self.move_left(reversed_board)
        return np.fliplr(new_board), score
    
    #this function operates when the best move possible is down and it changes the board accordingly
    def move_down(self, board):
        transposed = board.T #transposes the board
        reversed_board = np.fliplr(transposed) #crates the lateral inversion in the board array
        new_board, score = self.move_left(reversed_board)
        new_board = np.fliplr(new_board).T
        return new_board, score
    
    #this function operates when the best move possible is up and it changes the board accordingly
    def move_up(self, board):
        transposed = board.T #transposes the board
        new_board, score = self.move_left(transposed)
        return new_board.T, score

    def get_available_moves(self, board):
        moves = {}
        # evaluating all four moves
        for move, func in [('left', self.move_left),
                           ('right', self.move_right),
                           ('up', self.move_up),
                           ('down', self.move_down)]:
            new_board, _ = func(board)
            if not np.array_equal(new_board, board):# appending the moves only if they change the board configuration
                moves[move] = new_board
        return moves
    #this function evalutes the posiible moves for the given board 
    def is_move_possible(self, board):
        if 0 in board:
            return True
        for i in range(4):
            for j in range(4):
                if i < 3 and board[i][j] == board[i + 1][j]:
                    return True
                if j < 3 and board[i][j] == board[i][j + 1]:
                    return True
        return False
   #this function is for printing the board at each step
    def print_board(self):
        for row in self.board:
            print("\t".join(str(x).rjust(4) for x in row))
        print()

# heuristic evaluation function
def evaluate_board(board):
    #these are the weights for different features
    empty_weight = 2.7
    corner_weight = 1.0
    monotonicity_weight = 1.0
    smoothness_weight = 0.1
    merge_bonus_weight = 2.0

    # giving bonus score for the empty cells since ,more empty tiles means more mobility
    empty_cells = np.count_nonzero(board == 0)
    empty_score = empty_cells * empty_weight

    #giving bonus for having the maximum tile in a corner
    max_tile = np.max(board)
    corners = [board[0, 0], board[0, 3], board[3, 0], board[3, 3]]
    corner_bonus = max_tile * corner_weight if max_tile in corners else 0

    # prefering rows/cols sorted in certain directions
    monotonicity_score = 0
    bottom_row = board[3, :]
    left_col = board[:, 0]
    monotonicity_score += np.sum(np.diff(bottom_row) <= 0)
    monotonicity_score += np.sum(np.diff(left_col) >= 0)

    # Smoothness:Penalizeing large differences between neighbors
    smoothness_penalty = 0
    for i in range(4):
        for j in range(4):
            if board[i, j] != 0:
                if j < 3 and board[i, j+1] != 0:
                    smoothness_penalty += abs(board[i, j] - board[i, j+1])
                if i < 3 and board[i+1, j] != 0:
                    smoothness_penalty += abs(board[i, j] - board[i+1, j])
    smoothness_score = -smoothness_penalty * smoothness_weight

    # merge potential: counting adjacent pairs that could merge soon and adding them into score
    merge_potential = 0
    for i in range(4):
        for j in range(4):
            if board[i, j] != 0:
                if j < 3 and board[i, j] == board[i, j+1]:
                    merge_potential += 1
                if i < 3 and board[i, j] == board[i+1, j]:
                    merge_potential += 1
    merge_score = merge_potential * merge_bonus_weight
#evaluating the total score by combining all the factors
    total_score = empty_score + corner_bonus + monotonicity_score * monotonicity_weight + smoothness_score + merge_score
    return total_score #returning the total score 

# Expectimax algorithm 
def expectimax(board, depth, game):
    #chaecking if actually move possible
    if depth == 0 or not game.is_move_possible(board):
        return evaluate_board(board)
    moves = game.get_available_moves(board)
    if moves:#if there are available moves
        best_value = -float('inf')#assigning each move with a value
        for move, new_board in moves.items():
           # discounting up moves slightly 
            discount = 0.9 if move == 'up' else 1.0
            value = discount * expectimax_chance(new_board, depth - 1, game)
            best_value = max(best_value, value)
        return best_value#return the best value
    else:
        return evaluate_board(board)
#calculates scores for each random tiles situation
def expectimax_chance(board, depth, game):
    empty_cells = list(zip(*np.where(board == 0)))
    if not empty_cells:
        return evaluate_board(board)
    total_value = 0
    for cell in empty_cells:
        i, j = cell
        for tile, p in [(2, 0.9), (4, 0.1)]:
            new_board = board.copy()
            new_board[i, j] = tile
            value = expectimax(new_board, depth - 1, game)
            total_value += (p * value) / len(empty_cells)
    return total_value#returning the total value
#this function is getting the best move possible
def get_best_move(game, depth=4):
    moves = game.get_available_moves(game.board)
    if not moves:
        return None, None
    best_move = None
    best_value = -float('inf')
    move_values = {}
    for move, new_board in moves.items():
        discount = 0.9 if move == 'up' else 1.0
        value = discount * expectimax_chance(new_board, depth - 1, game)
        move_values[move] = value
        if value > best_value:
            best_value = value
            best_move = move
    #print(f"Move evaluations: {move_values}")
    return best_move, best_value

def play_game():
    game = Game2048()
    search_depth = 4  # can change depth accordingly higher the depth more the performance of the algorithm
    print("Initial board:")
    game.print_board()#printing the intial board
    

    while True:
        if 2048 in game.board:
            print("Reached 2048 tile!")
            break
        if not game.is_move_possible(game.board):
            print("No more moves. Game over!")
            break
       #evaluating the best move possible
        move, eval_value = get_best_move(game, depth=search_depth)
        #no best move possible
        if move is None:
            print("No valid move found.")
            break

        # executing the move obtained
        if move == 'left':
            game.board, _ = game.move_left(game.board)
        elif move == 'right':
            game.board, _ = game.move_right(game.board)
        elif move == 'up':
            game.board, _ = game.move_up(game.board)
        elif move == 'down':
            game.board, _ = game.move_down(game.board)

        # adding a new random tile in the board
        game.add_random_tile()
        game.move_count += 1

        # Logging the move and current board state
        print(f"Move #{game.move_count}: {move} (Eval: {eval_value:.2f})")
        game.print_board()
        time.sleep(0.1)  # slight delay for readabilityof the board

    print(f"Game finished in {game.move_count} moves")
    print(f"Final board:")
    game.print_board()
    print(f"Max tile: {np.max(game.board)}")

if __name__ == '__main__':
    play_game()