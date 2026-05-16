"""
war screen
version 4-8-2025
by fran ;)
"""
import pygame

from war_functions import *
from classes import Opponent


def wrap_text(text, font, limit):
    words = text.split(" ")
    lines = []
    current_line = []

    for word in words:
        test_line = " ".join(current_line + [word])

        if font.size(test_line)[0] <= limit:
            current_line.append(word)
        else:
            lines.append(" ".join(current_line))
            current_line = [word]

    if current_line:
        lines.append(" ".join(current_line))

    return lines

class Game:
    def __init__(self):
        pygame.init()

        # Game constants
        self.SCREEN_WIDTH = 720
        self.SCREEN_HEIGHT = 720
        self.CAPTION = "war"
        self.FPS = 60
        self.MOUSE = pygame.mouse
        pygame.display.set_caption(self.CAPTION)
        self.screen = pygame.display.set_mode([self.SCREEN_WIDTH, self.SCREEN_HEIGHT])
        self.clock = pygame.time.Clock()

        # Colors
        # I don't think im drawing the playing cards anytime soon
        self.BLACK = (0, 0, 0)
        self.DARK_GREY = (26, 26, 26)
        self.GREY = (126, 126, 126)
        self.WHITE = (255, 255, 255)
        self.OAK = (54, 35, 16)
        self.WOOD = (69, 51, 30)
        self.BEIGE = (99, 73, 55)
        self.GOLD = (255, 215, 0)

        # Fonts
        self.FONT_SS = pygame.font.Font(None, 24)
        self.FONT_RS = pygame.font.Font(None, 36)
        self.FONT_SM = pygame.font.Font(None, 48)
        self.FONT_MD = pygame.font.Font(None, 64)
        self.FONT_LG = pygame.font.Font(None, 96)

        # Images
        self.CARD_ICONS = {}
        for rank in range(1, 14):
            for suit in ['clubs', 'diamonds', 'hearts', 'spades']:
                self.CARD_ICONS[f"{rank}_{suit}"] = (pygame.image.load(f'card_icons/{rank}_{suit}.png')).convert_alpha()
        self.CARD_ICONS["black_back"] = pygame.image.load('card_icons/black_back.png').convert_alpha()
        self.CARD_ICONS["red_back"] = pygame.image.load('card_icons/red_back.png').convert_alpha()

        self.OPPONENT_IMGS = {
            "angry": pygame.image.load('opponent_imgs/angry.png').convert_alpha(),
            "irked": pygame.image.load('opponent_imgs/irked.png').convert_alpha(),
            "neutral": pygame.image.load('opponent_imgs/neutral.png').convert_alpha(),
            "smug": pygame.image.load('opponent_imgs/smug.png').convert_alpha(),
            "arrogant": pygame.image.load('opponent_imgs/arrogant.png').convert_alpha(),
        }
        for face, file in self.OPPONENT_IMGS.items():
            self.OPPONENT_IMGS[face] = pygame.transform.scale(file, (240, 240))

        self.START = 1
        self.PLAYING = 2
        self.END = 3
        self.MAX_DEBOUNCE = 1.3

        # Game vars
        self.running = True
        self.stage = self.START
        self.debounce = self.MAX_DEBOUNCE

        self.battling = False
        self.NORMAL_ZOOM = 1
        self.BATTLE_ZOOM = 2
        self.current_zoom = self.NORMAL_ZOOM
        # get distance from center, multiply by zoom, add back center
        # make scaled image

        self.winner = None
        self.player1 = []
        self.player2 = []
        self.p1_wins = 0
        self.p2_wins = 0
        self.opponent = Opponent(self.player2, 0)
        self.buttons = {}
        self.p1_win_deck = []
        self.p2_win_deck = []
        self.tie_cards = []
        
        self.turn_winner = None
        self.gain = None

    def zoom(self, rect):
        cx = self.SCREEN_WIDTH // 2
        cy = self.SCREEN_HEIGHT // 2

        x, y, w, h = rect

        nx = cx + (x - cx) * self.current_zoom
        ny = cy + (y - cy) * self.current_zoom
        nw = w * self.current_zoom
        nh = h * self.current_zoom

        return [nx, ny, nw, nh]

    def zoom_point(self, x, y):
        cx = self.SCREEN_WIDTH // 2
        cy = self.SCREEN_HEIGHT // 2

        nx = cx + (x - cx) * self.current_zoom
        ny = cy + (y - cy) * self.current_zoom

        return nx, ny

    def zoom_polygon(self, points):
        return [self.zoom_point(x, y) for (x, y) in points]

    def update_cards(self, player):
        """used Desmos for this. praise me now"""
        center = self.SCREEN_WIDTH // 2

        base = [67, 93] #2/3
        # 100, 140 # 3/3
        if player in [self.player1, self.p1_win_deck]:
            scale = 1.5 #3/3
            card_pos = [100, 530]
        else:
            scale = 0.5 #1/3
            card_pos = [130, 270]

        card_size = [round(base[0] * scale), round(base[1] * scale)]

        for i, card in enumerate(player):
            size = card_size[:]
            pos = [card_pos[0] + (i*20), card_pos[1]]
            if card.place == 'stage':
                size = base
                offset = 100 if player == self.player1 else -10
                pos = [center - (size[0] // 2), center - (size[1] // 2) + offset]
            elif card.place == 'won':
                size = [card_size[0] * 0.9, card_size[1] * 0.9]
                pos = [680 - pos[0] - size[0], pos[1]]
            elif card.place == 'tie':
                size = base
                pos = [center - (size[0] // 2) + 100, center - (size[1] // 2)]

            card.rect = pygame.Rect(self.zoom([*pos, *size]))

    def draw_cards(self, player):
        self.update_cards(player)

        for card in player:
            card_img = self.CARD_ICONS.get(f"{card.rank}_{card.suit}")
            if not card.shown:
                card_img = self.CARD_ICONS['black_back'] if card.suit in ['clubs', 'spades'] else self.CARD_ICONS['red_back']

            if (card.shown and card.place != 'won') or card in player[:3]:
                card_img = pygame.transform.scale(card_img, card.rect.size)
                self.screen.blit(card_img, card.rect)

        # hover
        if "deck" not in self.buttons.keys():
            self.buttons["deck"] = pygame.Rect([100, 530, 140, 140])

        if self.buttons["deck"].collidepoint(self.MOUSE.get_pos()) and not self.battling:
            pygame.draw.rect(self.screen, self.GOLD, self.buttons["deck"], 3)

    def draw_man(self):
        opponent_img = self.OPPONENT_IMGS[f"{self.opponent.face}"]
        opponent_rect = self.zoom([240, 60, *opponent_img.get_rect().size])
        opponent_x, opponent_y, opponent_w, opponent_h = opponent_rect
        opponent_img = pygame.transform.scale(opponent_img, (opponent_w, opponent_h))

        self.screen.blit(opponent_img, (opponent_x, opponent_y))
        self.draw_speech()

    def draw_speech(self):
        if self.opponent.talk_debounce > 0:
            self.opponent.talk_debounce -= 1/60

            padding = 5
            topleft = [468, 192]
            chat_msgs = wrap_text(self.opponent.speech, self.FONT_SS, 130)
            for msg in chat_msgs:
                txt = self.FONT_SS.render(msg, True, self.WHITE)
                tw, th = txt.get_width(), txt.get_height()
                pygame.draw.rect(self.screen, self.GREY, [topleft[0], topleft[1], tw + padding*2, th + padding*2])
                self.screen.blit(txt, txt.get_rect(topleft=[topleft[0] + padding, topleft[1] + padding]))
                topleft[1] += th + padding

            pygame.draw.polygon(self.screen, self.GREY, [(420, 180), (468, 200), (468, 192), (480, 192)]) # spiky part

    def draw_table(self):
        """more math. more Desmos"""
        pygame.draw.polygon(self.screen, self.OAK, self.zoom_polygon([(120, 240), (600, 240), (720, 720), (0, 720)]))

        for x in range(140, 581, 20):
            wood_color = self.BEIGE if x % 40 == 0 else self.WOOD
            t = (x - 120) / (600 - 120) # 0 0.5 1
            bottom_x = t * 720 # 0 360 720
            start = self.zoom_point(x, 240)
            end = self.zoom_point(bottom_x, 720)
            pygame.draw.line(self.screen, wood_color, start, end, 3)

    def draw_stats(self):
        if self.battling and self.current_zoom == self.BATTLE_ZOOM:
            if self.gain:
                txt = self.FONT_RS.render('You win!' if self.turn_winner == self.player1 else 'Opponent wins!', True, self.WHITE)
                self.screen.blit(txt, txt.get_rect(topleft=(100, 300)))
                msg = f"{sorted(self.gain, key=lambda x: x.rank)[1].rank} is larger"
            else:
                msg = "It's a tie."
            txt = self.FONT_RS.render(msg, True, self.WHITE)
            self.screen.blit(txt, txt.get_rect(topleft=(100, 330)))


        txt = self.FONT_RS.render(f"Cards: {len(self.player1) + len(self.p1_win_deck)}", True, self.WHITE)
        self.screen.blit(txt, txt.get_rect(topleft=(540, 650)))
        txt = self.FONT_RS.render(f"Wins: {self.p1_wins}", True, self.WHITE)
        self.screen.blit(txt, txt.get_rect(topleft=(540, 680)))

        txt = self.FONT_RS.render(f"Cards: {len(self.player2)  + len(self.p2_win_deck)}", True, self.WHITE)
        self.screen.blit(txt, txt.get_rect(topleft=(540, 60)))
        txt = self.FONT_RS.render(f"Wins: {self.p2_wins}", True, self.WHITE)
        self.screen.blit(txt, txt.get_rect(topleft=(540, 110)))

    def draw_start_screen(self):
        txt = self.FONT_LG.render("War", True, self.WHITE)
        self.screen.blit(txt, txt.get_rect(center=(self.SCREEN_WIDTH//2, self.SCREEN_HEIGHT//2)))

        txt = self.FONT_MD.render("Press SPACE to play", True, self.WHITE)
        self.screen.blit(txt, txt.get_rect(center=(self.SCREEN_WIDTH//2, self.SCREEN_HEIGHT//2 + 100)))

    def draw_end_screen(self):
        txt = self.FONT_LG.render(f"{self.winner} won!", True, self.WHITE)
        self.screen.blit(txt, txt.get_rect(center=(self.SCREEN_WIDTH//2, self.SCREEN_HEIGHT//2)))

        txt = self.FONT_MD.render("Press SPACE to play again", True, self.WHITE)
        self.screen.blit(txt, txt.get_rect(center=(self.SCREEN_WIDTH//2, self.SCREEN_HEIGHT//2 + 100)))

    def start_battle(self):
        self.turn_winner, self.gain = battle_cards(self.player1, self.player2)
        self.battling = True
        self.debounce = self.MAX_DEBOUNCE

    def new_game(self):
        # wow
        self.debounce = self.MAX_DEBOUNCE
        self.winner = None
        self.current_zoom = self.NORMAL_ZOOM
        self.battling = False
        deck = generate_deck()
        self.player1, self.player2 = deal_cards(deck)
        self.opponent.reset(self.player2)
        self.p1_win_deck = []
        self.p2_win_deck = []
        self.tie_cards = []
        self.turn_winner = None
        self.gain = None

        self.stage = self.PLAYING

    def check_win(self):
        if not self.player1 or not self.player2:
            p1_total = len(self.player1 + self.p1_win_deck)
            p2_total = len(self.player2 + self.p2_win_deck)
            if p1_total > p2_total:
                self.p1_wins += 1
                self.winner = "You"
            elif p1_total < p2_total:
                self.p2_wins += 1
                self.winner = "Opponent"
            else:
                self.winner = "Nobody"
            self.stage = self.END

    def process_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and self.stage in [self.START, self.END]:
                    self.new_game()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.stage == self.PLAYING:
                    for button, rect in self.buttons.items():
                        if button == 'deck' and rect.collidepoint(self.MOUSE.get_pos()) and not self.battling:
                            self.start_battle()

    def play_battle(self): #todo split this up maybe? do i have to? at least its not in update
        self.debounce = self.MAX_DEBOUNCE
        if self.current_zoom == self.NORMAL_ZOOM:
            self.current_zoom = self.BATTLE_ZOOM
        else:
            if self.gain:
                loser = self.player1 if self.player2 == self.turn_winner else self.player2
                gain_deck = self.p1_win_deck if self.turn_winner == self.player1 else self.p2_win_deck
                if self.tie_cards:
                    self.gain.extend(self.tie_cards)
                update_decks(self.turn_winner, loser, self.gain, gain_deck)
                self.gain = []
                self.tie_cards = []
                self.opponent.streak += 1 if self.turn_winner == self.player2 else -1
                op_won = True if self.turn_winner == self.player2 else False
            else:
                send_back(self.player1, self.player2, self.tie_cards)
                op_won = 'tie'
            self.battling = False
            self.current_zoom = self.NORMAL_ZOOM
            self.opponent.update_emotion()
            self.opponent.speak(op_won)

    def update(self):
        if self.stage == self.PLAYING:
            self.check_win()
        if self.battling:
            if self.debounce > 0:
                self.debounce -= 1/60
            elif self.debounce <= 0:
                self.play_battle()

    def render(self):
        self.screen.fill(self.BLACK)
        if self.stage == self.START:
            self.draw_start_screen()
        elif self.stage == self.PLAYING:
            self.draw_table()
            self.draw_man()
            self.draw_cards(self.player1)
            self.draw_cards(self.player2)
            self.draw_cards(self.p1_win_deck)
            self.draw_cards(self.p2_win_deck)
            self.draw_cards(self.tie_cards)
            self.draw_stats()
        elif self.stage == self.END:
            self.draw_end_screen()

    def run(self):
        while self.running:
            self.process_input()
            self.update()
            self.render()

            pygame.display.flip()
            self.clock.tick(self.FPS)
        pygame.quit()
