import pygame, random
class Card:
    def __init__(self, rank, suit, rect, place, shown=True):
        self.rank = rank
        self.suit = suit
        self.rect = rect
        self.place = place
        self.shown = shown
        #todo maybe add an owner. . .? ahhhh im tired

class Opponent:
    def __init__(self, deck, streak):
        self.deck = deck
        self.streak = streak
        self.face = 'neutral'
        self.emotions = ['angry', 'irked', 'neutral', 'smug', 'arrogant']
        # todo definitely add more messages
        self.won_messages = {
            'angry': ["Finally, some mercy.", "Will that get me anywhere, even?", "This success feels futile."],
            'irked': ["About time.", "Thank you.", "Luck bows to no one, not even you."],
            'neutral': ["Hmm!", "Well then.", "Thank you!"],
            'smug': ["This just keeps getting better.", "I'll try not to get too excited.", "Did you give me that one?"],
            'arrogant': ["Quit and spare yourself the embarrassment.", "Don't you know I sold my soul to this game?", "This deck is blessed."]
        }
        self.lose_messages = {
            'angry': ["............"],
            'irked': ["Whatever.", "And another one to the scale.", "I'll kill you if you're cheating."],
            'neutral': ["Hmm.", "That's fine.", "You're welcome."],
            'smug': ["I'll give you that one.", "Luck bows to no one, not even me.", "Here to threaten my good mood?"],
            'arrogant': ["Think you can come back?", "A fish in a body of sharks.", "This was starting to get boring."]
        }
        self.tie_messages = ["You can pray.", "May the odds be in your favor.", "I have a feeling about this next draw.", "Uh oh."]
        self.speech = ""
        self.talk_debounce = 0

    def update_emotion(self):
        limit = 8
        if self.streak <= -limit:
            self.face = self.emotions[0]
        elif self.streak <= -limit//2:
            self.face = self.emotions[1]
        elif self.streak < limit//2:
            self.face = self.emotions[2]
        elif self.streak < limit:
            self.face = self.emotions[3]
        else:
            self.face = self.emotions[4]

    def speak(self, won):
        self.talk_debounce = 1.5 # magic number...? i mean its just one... do i really care...
        # limit = 5
        # -5 -2.5 0 2.5 5
        #  0   1  2  3  4
        if won == 'tie':
            self.speech = random.choice(self.tie_messages)
        elif won:
            self.speech = random.choice(self.won_messages[self.face])
        else:
            self.speech = random.choice(self.lose_messages[self.face])

    def reset(self, deck):
        self.streak = 0
        self.speech = ""
        self.talk_debounce = 0
        self.face = 'neutral'
        self.deck = deck