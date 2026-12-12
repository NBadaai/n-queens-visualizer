import pygame
import math  
import time
import random

pygame.init()
WIDTH = 600

screen = pygame.display.set_mode((WIDTH+300,WIDTH+300))



# attacks logic
def attacks(board):
    h = 0
    for c1 in range(N):
        if board[c1] == -1:
            continue               # skip empty columns and dont count them
        for c2 in range(c1+1, N):
            if board[c2] == -1:
                continue           
            r1, r2 = board[c1], board[c2]
            if r1 == r2 or abs(r1 - r2) == abs(c1 - c2):
                h += 1
    return h

# text varabels
font = pygame.font.Font(None,24)
algo= "non"
attacks_v = 0
status_now = "IDK"


# for enamation
solver = None

# x and y mouse pos 
mx = 0
my = 0

N =4
BOX_SIZE = WIDTH  // N

# index = column , value = row of queen
bored = [-1]*N

# N change button
n_4_button = pygame.Rect(305, 75, 50, 50)    
n_8_button= pygame.Rect(425, 75, 50, 50)    
n_12_button = pygame.Rect(550, 75, 50, 50)  

# control Buttons
restart_button = pygame.Rect(280, 5, 100, 50) 
start_button   = pygame.Rect(400, 5, 100, 50) 
random_button  = pygame.Rect(520, 5, 100, 50)  

#Algorithm Selection 
#buttons 
Category_A_button = pygame.Rect(150, 820, 180, 50) 
Category_b_button = pygame.Rect(360, 820, 180, 50) 
Category_c_button = pygame.Rect(570, 820, 180, 50)  

#Category A: Steepest-Ascent
def sa_hc(board):
    current_h = attacks(board)
    step = 0
    MAX_STEPS = 100

    print("Initial Board:")
    #print_board(board)

    while step < MAX_STEPS:
        step += 1
        best_move = None
        best_h = current_h  

        # Check every possible move
        for c in range(N):
            orig_r = board[c]
            for r in range(N):
                if r == orig_r:
                    continue
                
                temp = board[:]
                temp[c] = r
                temp_h = attacks(temp)
                
                if temp_h < best_h:
                    best_h = temp_h
                    best_move = (c, r, best_h)

        if best_move == None:
            if current_h == 0:
                status_now = "SUCCESS: Reached Global Minimum"
                yield board,status_now
            else:
                status_now = "FAILURE: Stuck at Local Minimum"
                yield board,status_now
            return
        
        # Make the move
        c, r, score = best_move
        board[c] = r
        current_h = score

        yield board[:], "Solving..."
       # print_board(board)

        if current_h == 0:
            status_now = "SUCCESS: Reached Global Minimum!"
            yield board , status_now
            return
            
    return board , status_now

#Category B: Simulated Annealing

def simulated_annealing(board):
    current_h = attacks(board)
    T = 100.0        
    cooling_rate = 0.85 
    
    #print("============== STARTING ANNEALING ==============\n")
    #print("INITIAL BOARD:")
    #print_board(board)
    #time.sleep(2) 

    while T > 0.01:
        if current_h == 0:
           # print("================================================")
            yield board[:],"SOLVED (^-^)"
            #print_board(board)
            return 

        # Pick a random Queen (c) and a random new Row (r)
        c = random.randint(0, N-1) 
        r = random.randint(0, N-1) 
        old_r = board[c]
        
        if old_r == r: continue 

        temp = board[:]
        temp[c] = r
        temp_h = attacks(temp)
        delta = temp_h - current_h
        
        print("------------------------------------------------")
        print(f"Temp: {T:.1f}")
        print(f"PROPOSED MOVE: Move Queen in Col {c} from Row {old_r} to Row {r}")
        print(f"SCORES: Current h={current_h} | Proposed h={temp_h} | Delta = {delta}")
        
        accepted = False
        
        if delta <= 0: # Better or equal move
            accepted = True
            print("DECISION: Accepted (^^) (Better or equal move)")
        else: # Worse move
            p = math.exp(-delta / T)
            rand = random.random()
            print(f"BAD MOVE (O_O) Calculating Probability: P = e^(-{delta}/{T:.1f}) = {p:.2f}")
            print(f"Rolling the dice... Rolled: {rand:.2f}")
            
            if rand < p:
                accepted = True
                print("DECISION: Accepted the BAD move ┐(￣ー￣)┌ (Rolled < P)")
            else:
                accepted = False
                print("DECISION: Rejected the BAD move. (Rolled >= P)") 

        # Update the board if accepted
        if accepted:
            print("\n--- OLD BOARD STATE ---")
            #print_board(board)
            
            board = temp
            current_h = temp_h
            
            print("--- NEW BOARD STATE ---")
            #print_board(board)
            #time.sleep(1.5)
        else:
            #time.sleep(0.5)
            pass
        
        # Cool down
        T = T * cooling_rate
        yield board[:], "Solving..."
        
    #print("\nStopped: Too cold (Frozen). We are stuck in a Local Minimum.")
   # print_board(board)
    yield  board[:] ,"We are stuck in a Local Minimum." 


#Category C :  Constraint Satisfaction Problem (Backtracking with Forward Checking OR MRV/LCV:
def csp_solver(board):

    fixed = {i for i in range(N) if board[i] != -1}

    domains = {i: list(range(N)) for i in range(N)}

    def is_safe(col, row, board):
        for c in range(N):
            if board[c] == -1:
                continue
            r = board[c]

            if r == row or abs(r - row) == abs(c - col):
                return False
        return True

    def forward_check(col, row, domains, board):
        new_domains = {c: domains[c][:] for c in domains}

        for c in range(N):
            if board[c] != -1 or c == col:
                continue

            valid = []
            for r in new_domains[c]:
                if r != row and abs(r - row) != abs(c - col):
                    valid.append(r)

            new_domains[c] = valid

            if len(valid) == 0:
                return None

        return new_domains

    def select_mrv(domains, board):
        unassigned = [c for c in range(N) if board[c] == -1]
        return min(unassigned, key=lambda c: len(domains[c]))

    def backtrack(board, domains):

        if -1 not in board:
            yield board[:], "SOLVED"
            return

        col = select_mrv(domains, board)

        for row in domains[col]:

            if not is_safe(col, row, board):
                continue

            board[col] = row
            yield board[:], "Solving..."

            new_domains = forward_check(col, row, domains, board)

            if new_domains is not None:
                yield from backtrack(board, new_domains)

                if -1 not in board:
                    return

            #  backtrack
            board[col] = -1
            yield board[:], "Solving..."

    yield from backtrack(board, domains)






running = True
while running:
    
    # event check for x button
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()

            # Board area starts at (150, 150), size 600×600
            rel_x = mx - 150
            rel_y = my - 150
            # ditation after the relay
            if 0 <= rel_x < WIDTH and 0 <= rel_y < WIDTH:
                click_col = rel_x // BOX_SIZE
                click_row = rel_y // BOX_SIZE
                bored[click_col] = click_row
            print(f"bored stat: {bored}")

    screen.fill((0,0,0))



    #draw loop for board
    for row in range(N):
        for col in range(N):
            x = (col * BOX_SIZE) +150
            y = (row * BOX_SIZE) +150

            if (row + col) % 2 == 0:
                color = (250,250,250)
            else:
                color = (100,200,100)

            pygame.draw.rect(screen, color, (x, y, BOX_SIZE, BOX_SIZE))

            # queen drawing
            #is ther queen in this colwon and is it it 
            if bored[col]==row:
                center_x = x+(BOX_SIZE//2)
                center_y = y+(BOX_SIZE//2)
                radius = (BOX_SIZE//2)-10
                pygame.draw.circle(screen,(0,0,0),(center_x,center_y),radius)

    # button cliking detection
    if n_4_button.collidepoint(mx,my):
        N = 4
        bored = [-1]*N
        BOX_SIZE = WIDTH  // N
        status_now = "IDK"
        mx = 0
        my = 0

    if n_8_button.collidepoint(mx,my):
        N = 8
        bored = [-1]*N
        BOX_SIZE = WIDTH  // N
        status_now = "IDK"
        mx = 0
        my = 0

    if n_12_button.collidepoint(mx,my):
        N = 12
        bored = [-1]*N
        BOX_SIZE = WIDTH  // N
        status_now = "IDK"
        mx = 0
        my = 0

    if restart_button.collidepoint(mx,my):
        bored = [-1]*N
        status_now = "IDK"
        solver = None

        mx = 0
        my = 0


    if start_button.collidepoint(mx,my):
        if algo == "non":
            pass

        if algo == "Steepest-Ascent":
            solver = sa_hc(bored)

            mx = 0
            my = 0

        if algo == "Simulated Annealing":
            solver = simulated_annealing(bored)
            mx = 0
            my = 0

        if algo == "CSP":
            solver = csp_solver(bored[:])
            mx = 0
            my = 0

        else:
            pass

    if random_button.collidepoint(mx,my):
        for i in range(N):
            bored[i] = random.randint(0,N-1)
        mx = 0
        my = 0

    ### c For Categories A , b & c buttons logic
    if Category_A_button.collidepoint(mx,my):
        if -1 in bored:
            algo = "full bored needed"
        else:
            algo = "Steepest-Ascent"


    if Category_b_button.collidepoint(mx,my):
        if -1 in bored:
            algo = "full bored needed"
        else:
            algo = "Simulated Annealing"

        mx = 0
        my = 0
    if Category_c_button.collidepoint(mx,my):
        algo = "CSP"
        mx = 0
        my = 0

    #updata the h
    attacks_v = attacks(bored)

    # draw the ainmation of q
    if solver is not None:
        try:
            bored, status_now = next(solver)
            pygame.time.delay(200)  
        except StopIteration:
            solver = None



    # draw the text
    pygame.draw.rect(screen, (50,50,50) ,n_4_button)
    text = font.render("4", True, (255, 255, 255))
    text_rect = text.get_rect(center=n_4_button.center)
    screen.blit(text, text_rect)

    pygame.draw.rect(screen, (50,50,50) ,n_8_button)
    text = font.render("8", True, (255, 255, 255))
    text_rect = text.get_rect(center=n_8_button.center)
    screen.blit(text, text_rect)

    pygame.draw.rect(screen, (50,50,50) ,n_12_button)
    text = font.render("12", True, (255, 255, 255))
    text_rect = text.get_rect(center=n_12_button.center)
    screen.blit(text, text_rect)



    pygame.draw.rect(screen, (50,50,50) ,restart_button)
    text = font.render("restart", True, (255, 255, 255))
    text_rect = text.get_rect(center=restart_button.center)
    screen.blit(text, text_rect)


    pygame.draw.rect(screen, (50,50,50) ,start_button)
    text = font.render("start", True, (255, 255, 255))
    text_rect = text.get_rect(center=start_button.center)
    screen.blit(text, text_rect)


    pygame.draw.rect(screen, (50,50,50) ,random_button)
    text = font.render("randomize", True, (255, 255, 255))
    text_rect = text.get_rect(center=random_button.center)
    screen.blit(text, text_rect)



    pygame.draw.rect(screen, (50,50,50) ,Category_A_button)
    text = font.render("Steepest-Ascent", True, (255, 255, 255))
    text_rect = text.get_rect(center=Category_A_button.center)
    screen.blit(text, text_rect)


    pygame.draw.rect(screen, (50,50,50) ,Category_b_button)
    text = font.render("Simulated Annealing", True, (255, 255, 255))
    text_rect = text.get_rect(center=Category_b_button.center)
    screen.blit(text, text_rect)


    pygame.draw.rect(screen, (50,50,50) ,Category_c_button)
    text = font.render("csp", True, (255, 255, 255))
    text_rect = text.get_rect(center=Category_c_button.center)
    screen.blit(text, text_rect)

    

    selected_algo = font.render(f"selected: = {algo}",True,(255,255,255))
    screen.blit(selected_algo,(380,750))

    status = font.render(f"status = {status_now}",True,(255,255,255))
    screen.blit(status,(380,770))

    attacks_now = font.render(f"attacks = {attacks_v}",True,(255,255,255))
    screen.blit(attacks_now,(380,790))


    pygame.display.flip()

    
    
pygame.quit()
            