"""
functions for war
fran
version 4-6-2026
"""
import random
from classes import Card

def shuffle_cards(deck): #todo if it does one line, does it really need to be a function?
    random.shuffle(deck)

def generate_deck():
    deck = []
    suits = ['clubs', 'diamonds', 'hearts', 'spades']
    for rank in range(1, 14):
        for suit in suits:
            new_card = Card(rank, suit, [0, 0, 40, 56], 'deck', False)
            deck.append(new_card)
    shuffle_cards(deck)
    return deck

def deal_cards(deck):
    return deck[:26], deck[26:]

def send_back(deck1, deck2, tie_deck):
    c1, c2 = deck1.pop(0), deck2.pop(0)
    c1.place = 'tie'
    c2.place = 'tie'
    tie_deck.extend([c1, c2])

def battle_cards(hand1: list, hand2: list):
    card1 = hand1[0]
    card2 = hand2[0]
    card1.shown = True
    card2.shown = True
    card1.place = 'stage'
    card2.place = 'stage'

    if card1.rank > card2.rank:
        return hand1, [card1, card2]
    elif card1.rank < card2.rank:
        return hand2, [card1, card2]
    else:
        return 'tie', []

def update_decks(winner, loser, gain, gain_deck):
    for card in gain:
        card.place = 'won'
        if card in loser: loser.remove(card)
        if card in winner: winner.remove(card)
        gain_deck.append(card)