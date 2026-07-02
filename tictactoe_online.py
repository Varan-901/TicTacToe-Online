#TIC-TAC-TOE ONLINE

import pygame,socket,threading,queue,random

# I)INITIALIZATION AND VARIABLE DECLARATION:
pygame.init()

#Global Constants (for pygame):
SCREEN_WIDTH, SCREEN_HEIGHT = 600,600
screen = pygame.display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT))
pygame.display.set_caption("Tic-Tac-Toe Online")

fps = 60
clock = pygame.time.Clock()

#Fonts:
title_font = pygame.font.SysFont("rockwellextra", 38,bold = True)
text_font1 = pygame.font.SysFont("tempusansitc", 36)
text_font2 = pygame.font.SysFont("nirmalatext", 30,italic = True)

#Other Variables (for game & server logic):
new_press = True
grid_size = 3
local_nickname, opponent_nickname = "",""
scores = {}
scoreUpdateFlag = False

host_addr = "localhost"
port = 29483

NET_QUEUE = queue.Queue()
GRID_RECT = pygame.Rect(100,50,400,400)



# II) CLASS DEFINITIONS:
class Button:
    def __init__(self,text,x,y,width,height,enabled = True,color = (200,200,200)):
        self.text = text
        self.rect = pygame.Rect(x,y,width,height)
        self.enabled = enabled
        self.color = color

        self.draw()

    def draw(self):
        if not self.enabled:
            b_color = (54,54,54)
        else:
            b_color = self.color
            if self.rect.collidepoint(pygame.mouse.get_pos()):
                b_color = tuple(self.color[_] + (15,15,15)[_] for _ in range(3))
                
        pygame.draw.rect(screen,b_color,self.rect,border_radius = 6)
        pygame.draw.rect(screen,"black",self.rect,2,border_radius = 6)

        txt = text_font1.render(self.text,True,"black")
        screen.blit(txt,(self.rect.x + (self.rect.width - txt.get_width()) // 2, self.rect.y + (self.rect.height - txt.get_height())//2))

    def check_click(self):
        return (self.enabled and self.rect.collidepoint(pygame.mouse.get_pos()) and pygame.mouse.get_pressed()[0])


class GameState:
    def __init__(self,size):
        self.size = size
        self.reset()

    def reset(self,starting_player = "X"):
        global scoreUpdateFlag
        self.board = [[""] * self.size for _ in range(self.size)]
        self.turn = starting_player
        self.counter = 0
        self.game_over = False
        scoreUpdateFlag = False
    
    def check_winner(self):
        #Rows:
        for i in range(self.size):
            if self.board[i].count(self.board[i][0]) == self.size and self.board[i][0] != "":
                return self.board[i][0], [(i,j) for j in range(self.size)]
            
        #Colums:
        for i in range(self.size):
            col = [self.board[r][i] for r in range(self.size)]
            if col.count(col[0]) == self.size and col[0] != "":
                return col[0], [(r,i) for r in range(self.size)]
        
        #Diagonals:
        if all(self.board[i][i] == self.board[0][0] != "" for i in range(self.size)):
            return self.board[0][0], [(i,i) for i in range(self.size)]
        if all(self.board[i][self.size-i-1] == self.board[0][self.size-1] != "" for i in range(self.size)):
            return self.board[0][self.size-1], [(i,self.size-i-1) for i in range(self.size)]

        return None,[]
    


# III) GAME LOGIC:
#1) Networking Logic:
def host_game(host,port):
    def thread_func():
        server = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        server.bind((host,port))
        server.listen(1)

        client,addr = server.accept()
        NET_QUEUE.put(("HOST",client))
        server.close()
    threading.Thread(target = thread_func,daemon = True).start()

def join_game(host,port):
    def thread_func():
        client = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        client.connect((host,port))
        NET_QUEUE.put(("CLIENT",client))
    threading.Thread(target = thread_func, daemon = True).start()


#2) Drawing Functions (for game grid and marks):
def draw_grid(state):
    cell_w = GRID_RECT.width // state.size
    cell_h = GRID_RECT.height // state.size

    for i in range(1,state.size):
        pygame.draw.line(screen,"black",(GRID_RECT.left,GRID_RECT.top + i * cell_h),(GRID_RECT.right,GRID_RECT.top + i * cell_h),5)
        pygame.draw.line(screen,"black",(GRID_RECT.left + i * cell_w,GRID_RECT.top),(GRID_RECT.left + i * cell_w, GRID_RECT.bottom),5)
    
def draw_marks(state,winning_positions = None):
    cell_w = GRID_RECT.width // state.size
    cell_h = GRID_RECT.height // state.size

    for r in range(state.size):
        for c in range(state.size):
            mark = state.board[r][c]
            cx = GRID_RECT.left + c * cell_w + cell_w//2
            cy = GRID_RECT.top + r * cell_h + cell_h//2

            if mark == "X":
                if winning_positions and (r,c) in winning_positions:
                    pygame.draw.line(screen,(255,223,0), (cx - 30,cy - 30),(cx + 30,cy + 30),7)
                    pygame.draw.line(screen,(255,223,0), (cx + 30,cy - 30),(cx - 30,cy + 30),7)
                else:
                    pygame.draw.line(screen,(32,72,82), (cx - 30,cy - 30),(cx + 30,cy + 30),7)
                    pygame.draw.line(screen,(32,72,82), (cx + 30,cy - 30),(cx - 30,cy + 30),7)
            
            elif mark == "O":
                if winning_positions and (r,c) in winning_positions:
                    pygame.draw.circle(screen,(255,223,0),(cx,cy), min(cell_w,cell_h)//3,7)
                else:
                    pygame.draw.circle(screen,(242,85,96),(cx,cy), min(cell_w,cell_h)//3,7)


#3) Main Game Screens
def title_screen():
    global new_press

    title_run = True
    while title_run:
        clock.tick(fps)
        screen.fill((67,145,75))

        title = title_font.render("TIC-TAC-TOE ONLINE",True,(227,227,227))
        screen.blit(title,(SCREEN_WIDTH // 2 - title.get_width()//2,120))

        pygame.draw.line(screen,(32,72,82),(SCREEN_WIDTH//2 - 75,170),(SCREEN_WIDTH//2 - 15,230),7)
        pygame.draw.line(screen,(32,72,82),(SCREEN_WIDTH//2 - 15,170),(SCREEN_WIDTH//2 - 75,230),7)
        pygame.draw.circle(screen,(242,85,96),(SCREEN_WIDTH//2 + 40,200),30,7)
        start_button = Button("Start",200,370,200,45)
        quit_button = Button("Quit",200,470,200,45)

        if pygame.mouse.get_pressed()[0] and new_press:
            new_press = False
            if start_button.check_click():
                return
            if quit_button.check_click():
                title_run = False

        if not pygame.mouse.get_pressed()[0] and not new_press:
            new_press = True

        pygame.draw.rect(screen,(42, 89, 47),(0,0,SCREEN_WIDTH,SCREEN_HEIGHT),15,5)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                title_run = False

        pygame.display.update()
    pygame.quit()


def lobby_screen():
    global new_press, host_addr,port, grid_size, local_nickname, opponent_nickname

    nickname_box = pygame.Rect(150,150,300,40)
    gridsize_box = pygame.Rect(250,280,80,40)
    gridsize_text = str(grid_size)
    button_pressed = False
    nickname_typing = False
    gridsize_typing = False

    lobby_run = True
    while lobby_run:
        clock.tick(fps)
        screen.fill((118,80,180))


        pygame.draw.rect(screen,(163, 163, 163) if nickname_typing else "white",nickname_box,0,5)
        pygame.draw.rect(screen,"black",nickname_box,2,5)
        pygame.draw.rect(screen,(163, 163, 163) if gridsize_typing else "white",gridsize_box,0,5)
        pygame.draw.rect(screen,"black",gridsize_box,3,5)

        nick_label = text_font1.render("Enter Nickname:",True,"white")
        grid_label = text_font1.render("Choose Grid Size (3,4,5,6):",True,"white")
        screen.blit(nick_label,(SCREEN_WIDTH//2 - nick_label.get_width()//2,110))
        screen.blit(grid_label,(SCREEN_WIDTH//2 - grid_label.get_width()//2, 230))

        nick_display = text_font2.render(local_nickname,True,"black")
        screen.blit(nick_display,(nickname_box.x + (nickname_box.width - nick_display.get_width())//2,nickname_box.y))
        grid_display = text_font2.render(gridsize_text,True,"black")
        screen.blit(grid_display,(gridsize_box.x + (gridsize_box.width - grid_display.get_width())//2,gridsize_box.y))


        nickname_valid = len(local_nickname) >= 1
        gridsize_valid = len(gridsize_text) == 1 and gridsize_text in ('3','4','5','6')
        
        host_button = Button("HOST GAME",50,470,200,45,enabled = (nickname_valid and gridsize_valid and not button_pressed),color = (74,150,93))
        join_button = Button("JOIN GAME",350,470,200,45,enabled = (nickname_valid and gridsize_valid and not button_pressed),color = (60,117,150))
                    

        if pygame.mouse.get_pressed()[0] and new_press:
            new_press = False

            nickname_typing = True if nickname_box.collidepoint(pygame.mouse.get_pos()) else False
            gridsize_typing = True if gridsize_box.collidepoint(pygame.mouse.get_pos()) else False

            if nickname_valid:
                if host_button.check_click():
                    host_game(host_addr,port)
                    button_pressed = True
                    serverstatus_text = text_font1.render(f"Hosting at IP: {host_addr}::{port}",True,"grey")

                if join_button.check_click():
                    join_game(host_addr,port)
                    button_pressed = True
                    serverstatus_text = text_font1.render(f"Trying to join at IP: {host_addr}::{port}",True,"grey")
                    gridsize_text = "X"
            
        if button_pressed:
                screen.blit(serverstatus_text,(100,400))

        if not pygame.mouse.get_pressed()[0] and not new_press:
            new_press = True

        
        try:
            #sending local details
            role,sock = NET_QUEUE.get_nowait()
            sock.sendall(f"NICK,{local_nickname},{gridsize_text}".encode("utf-8"))
            
            #receiving opponent details when sent
            data = sock.recv(1024).decode("utf-8")
            tag,oppname,new_size = data.split(",",2)
            opponent_nickname = oppname

            symbol = "X" if role == "HOST" else "O"
            if role == "HOST":
                grid_size = int(gridsize_text)
            elif role == "CLIENT":
                grid_size = int(new_size)
            return (role,sock,grid_size,symbol,local_nickname,opponent_nickname)
        except queue.Empty:
            pass

        
        pygame.draw.rect(screen,(72, 48, 110),(0,0,SCREEN_WIDTH,SCREEN_HEIGHT),15,5)

        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    title_screen()

                if nickname_typing:
                    if event.key == pygame.K_BACKSPACE:
                        local_nickname = local_nickname[:-1]
                    elif len(local_nickname) < 12:
                        local_nickname += event.unicode
                elif gridsize_typing:
                    if event.key == pygame.K_BACKSPACE:
                        gridsize_text = "-"
                    elif event.unicode in ('3','4','5','6'):
                        gridsize_text = event.unicode
            if event.type == pygame.QUIT:
                lobby_run = False

        pygame.display.update()
    pygame.quit()


def game_screen(role,sock,size,symbol,local_name,opponent_name):
    global new_press,scores,scoreUpdateFlag

    pygame.display.set_caption(f"Tic Tac Toe: {local_name} ({symbol})")

    state = GameState(size)
    if role == "HOST":
        starter = random.choice(("X","O"))
        state.reset(starter)
        if sock:
            sock.sendall(f"START,{starter}".encode("utf-8"))
        else:
            state.reset("X")
        
    opponent = "O" if symbol == "X" else "X"
    scores = {local_name: 0, opponent_name: 0}
    
    def recv_thread():
        if not sock:
            return
        while True:
            try:
                data = sock.recv(1024).decode("utf-8")
                if not data:
                    break

                cmd,*rest = data.split(",")
                if cmd == "MOVE":
                    r,c = map(int,rest)
                    state.board[r][c] = opponent
                    state.counter += 1
                    state.turn = symbol
                    if state.check_winner()[0] or state.counter == size**2:
                        state.game_over = True
                elif cmd == "RESET" or cmd == "START":
                    starter = rest[0]
                    state.reset(starter)
 
            except:
                break
    if sock:
        threading.Thread(target = recv_thread,daemon = True).start()

    game_run = True
    while game_run:
        clock.tick(fps)
        screen.fill((44,153,111))

        winner, winning_positions = state.check_winner()
        draw_grid(state)
        draw_marks(state,winning_positions if winner else None)

        info_y = SCREEN_HEIGHT - 100
        pygame.draw.rect(screen,(158,73,47),(0,info_y, SCREEN_WIDTH,100))

        pygame.draw.rect(screen,(30, 99, 73),(0,0,SCREEN_WIDTH,info_y + 5),15,5)
        pygame.draw.rect(screen,(107, 50, 32),(0,info_y,SCREEN_WIDTH,105),7,5)

        restart_button = None

        if state.game_over and symbol == "X":
            restart_button = Button("Restart?",210,info_y + 50,200,40)

        if state.game_over:
            win_text = text_font2.render(f"{local_name if winner == symbol else opponent_name} ({winner}) has Won!" if winner else "Its a Draw!", True, "white")
            screen.blit(win_text,(SCREEN_WIDTH // 2 - win_text.get_width() //2 , info_y + 5))

            if symbol == "O":
                waiting_text = text_font2.render("Waiting for host...",True,"white")
                screen.blit(waiting_text,(SCREEN_WIDTH // 2 - waiting_text.get_width() // 2, info_y + 50))

            if not scoreUpdateFlag and winner:
                scores[local_name if winner == symbol else opponent_name] += 1
                scoreUpdateFlag = True
        else:
            status_text = text_font2.render(f"{"Your" if state.turn == symbol else (opponent_name + 's')} Turn! ({state.turn})",True,"white")
            screen.blit(status_text, (SCREEN_WIDTH // 2 - status_text.get_width() // 2, info_y + 5))

        playerScore_text = text_font2.render(f"{local_name}: {scores[local_name]}",True,(180,180,180))
        opponentScore_text = text_font2.render(f"{opponent_name}: {scores[opponent_name]}",True,(180,180,180))
        screen.blit(playerScore_text,(10,info_y + 5))
        screen.blit(opponentScore_text,(SCREEN_WIDTH - opponentScore_text.get_width() - 5,info_y + 5))
        
        if pygame.mouse.get_pressed()[0] and new_press:
            new_press = False
            if restart_button and restart_button.check_click():
                if role == "HOST":
                    starter = random.choice(("X","O"))
                    state.reset(starter)
                    if sock:
                        sock.sendall(f"RESET,{starter}".encode("utf-8"))

            if not state.game_over and state.turn == symbol:
                mx,my = pygame.mouse.get_pos()
                if GRID_RECT.collidepoint((mx,my)):
                    cell_w = GRID_RECT.width//size
                    cell_h = GRID_RECT.height //size
                    
                    c = (mx-GRID_RECT.left)//cell_w
                    r = (my-GRID_RECT.top)//cell_h
                    if state.board[r][c] == "":
                        state.board[r][c] = symbol
                        state.counter += 1
                        state.turn = opponent

                        if state.check_winner()[0] or state.counter == size**2:
                            state.game_over = True
                        if sock:
                            sock.sendall(f"MOVE,{r},{c}".encode('utf-8'))

        if not pygame.mouse.get_pressed()[0] and not new_press:
            new_press = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_run = False

        pygame.display.update()
    pygame.quit()



if __name__ == "__main__":
    title_screen()
    role,sock,size,symbol,local_name,opponent_name = lobby_screen()
    game_screen(role,sock,size,symbol,local_name,opponent_name)