'''Co trzeba zrobić:
Rozpisać przebieg gry (dokładnie, foolproof)
Upewnić się że terminal wyświetla wszystko poprawnie
Mechanika działa, itp.

Zaznaczyć miejsca gdzie ai będzie podejmować decyzje, upewnić się, że może podejmować dobre decyzje, mechanism nagrody, itp.
Wytrenować
Oprawa graficzna
Done'''
import random
random.seed(10)

def generate_binary(probability_of_one):
    return 1 if random.random() < probability_of_one else 0

class Card:
    def __init__(self, suit, rank, value):
        self.suit = suit
        self.rank = rank
        self.value = value

    def __repr__(self):
        return f"{self.rank} of {self.suit}"

class Deck:
    suits = ['Hearts', 'Diamonds', 'Clubs', 'Spades']
    ranks = ['9', '10', 'J', 'Q', 'K', 'A']
    values = {'9': 0, '10': 10, 'J': 2, 'Q': 3, 'K': 4, 'A': 11}

    def __init__(self):
        self.cards = [Card(suit, rank, self.values[rank]) for suit in self.suits for rank in self.ranks]
        self.shuffle()

    def shuffle(self):
        random.shuffle(self.cards)

    def deal(self, num):
        return [self.cards.pop() for _ in range(num)]

class Joker_hand:
    def __init__(self, name_joker):
        self.name_joker = name_joker
        self.composition = []
    def receive_cards_joker(self, cards):
        self.composition.extend(cards)
    def __repr__(self):
        return f"Joker_hand: {self.composition}"

class Player:
    def __init__(self, name):
        self.name = name
        self.hand = []
        self.allowed_cards = []
        self.played_cards=[] # visible for all
        self.seen_cards=[] #visible for all
        self.lead_parameter=0
        self.previous_turn_won=0 #for turns
        self.score=0
        self.round_score=0
        self.bid=0
        self.still_bidding=1
        self.must_score=0
        self.uzył_bomby=1 #1 znaczy nie, 0, brak bomby do wykorzystania. Jako że tutaj jest 1 na całą grę, no issues

    def receive_cards(self, cards):
        self.hand.extend(cards)

    def give_card(self, card):
        place=0
        removed_card=None
        for card_held in self.hand:
            if card.rank == card_held.rank:
                if card.suit == card_held.suit:
                    removed_card=self.hand.pop(place)
            place+=1
        return removed_card

    def is_card_allowed(self, card):
        card_on_hand=False
        for card_held in self.allowed_cards:
            if card.rank == card_held.rank:
                if card.suit == card_held.suit:
                    card_on_hand=True
        return card_on_hand

    def find_allowed_cards(self, table):
        self.allowed_cards=[]
        if table.on_top:
            allowed_suit=table.on_top[0].suit
            for card in self.hand:
                if card.suit == allowed_suit:
                    self.allowed_cards.append(card)
            if not self.allowed_cards:
                self.allowed_cards=self.hand.copy()
        else:
            self.allowed_cards=self.hand.copy()

    def test_meldunku(self, card, table):
        meldunek_ranks=['K','Q']
        if card.rank in meldunek_ranks:
            meldunek_ranks.remove(card.rank)
            for card_held in self.hand:
                if card.suit == card_held.suit:
                    if meldunek_ranks[0] == card_held.rank:
                        table.meldunek=card.suit
                        self.round_score+=self.punkty_meldunku(card)



    def play_card(self, mode, table): # mode 1 is manual, mode 2 is random
        print(self.hand)
        if mode == 1:
            print(f"{self.name} enter a first card to play. Use format 'rank of suit', e.g., '10 of Hearts'.")
            card_input = input("Enter card: ").strip()
            rank, suit = card_input.split(' of ')
            value = Deck.values.get(rank, 0)
            card = Card(suit, rank, value)
            self.find_allowed_cards(table)
            on_hand_check = self.is_card_allowed(card)
            if not on_hand_check:
                print("Invalid card, please enter again.")
                self.play_card(mode, table)
            table.receive_cards(card)
            self.give_card(card)
            self.played_cards.append(card)
            self.test_meldunku(card, table)
            if table.suit is None:
                table.suit=card.suit
        if mode == 2:
            self.find_allowed_cards(table)
            card = random.choice(self.allowed_cards)
            self.hand.remove(card)
            table.receive_cards(card)
            self.played_cards.append(card)
            self.test_meldunku(card, table)
            if table.suit is None:
                table.suit=card.suit


    def submit_bid(self, standing_bid, other_people_bidding):
        new_bid=0
        print(f'the standing bid is {standing_bid}')
        choice_1 = input(f"{self.name} do you want to (1) continue bidding or (2) stop bidding? Enter 1 or 2: ")
        if choice_1 == '1':
            choice_2 = input(f"What is your {self.name}? Enter an integer divisible by 5 and larger than {standing_bid} and less than 400: ")
            choice_2=int(choice_2)
            if choice_2 > standing_bid and choice_2%5==0 and choice_2<=400:
                self.bid = choice_2
                new_bid = choice_2
            else:
                print("Invalid choice, please enter a valid bid")
                self.submit_bid(standing_bid, other_people_bidding)
        elif choice_1 == '2':
            self.still_bidding=0
            new_bid = standing_bid
        else:
            print("Invalid choice, please enter 1 or 2.")
            self.submit_bid(standing_bid, other_people_bidding)
        return new_bid

    def punkty_meldunku(self, card):
        meldunek_dictionary = {'Hearts': 100, 'Diamonds': 80, 'Clubs': 60, 'Spades': 40}
        punkty = meldunek_dictionary[card.suit]
        print(f"Jest meldunek, za {punkty}.")
        return punkty

    def punkty_po_rundzie(self):
        if self.must_score!=0:
            if self.must_score<=self.round_score:
                self.score+=self.must_score
            else:
                self.score-=self.must_score
        elif self.score>=800:
            pass
        else:
            self.score+=self.round_score

    def player_cleanup_after_round(self):
        self.punkty_po_rundzie()
        self.allowed_cards = []
        self.seen_cards = []
        self.played_cards = []
        self.previous_turn_won = 0
        self.round_score = 0
        self.bid = 0
        self.still_bidding = 1
        self.must_score = 0

    def decide_bomb(self, player_turn_order, mode): # mode 1 is manual, mode 2 is automatic
        bomb_played=False
        if self.uzył_bomby==1:
            if mode==1:
                choice_4 = input(f"{self.name} do you want to (1) use bomb or (2) pass? Enter 1 or 2: ")
                if choice_4=='1':
                    bomb_played=True
                    self.uzył_bomby=0
                elif choice_4=='2':
                    pass
                else:
                    print("Invalid choice, please enter 1 or 2.")
                    self.decide_bomb(player_turn_order, mode)

            else:
                choice_4 = generate_binary(0.8)+1
                if choice_4==1:
                    bomb_played=True
                    self.uzył_bomby=0
                elif choice_4==2:
                    pass
        return bomb_played

    def player_cleanup_after_bomb(self):
        self.allowed_cards = []
        self.seen_cards = []
        self.played_cards = []
        self.previous_turn_won = 0
        self.round_score = 0
        self.bid = 0
        self.still_bidding = 1
        self.must_score = 0








    def __repr__(self):
        return f"{self.name} with hand: {self.hand}"

class Table:
    def __init__(self, name):
        self.name = name
        self.suit = None
        self.on_top = []
        self.meldunek = None

    def receive_cards(self, cards):
        self.on_top.append(cards)

    def find_winning_card_index(self):
        winner_index=0
        candidates_of_suite=[]
        candidates_of_meldunek=[]
        for card in self.on_top:
            if card.suit == self.suit:
                candidates_of_suite.append(card)
            if card.suit == self.meldunek:
                candidates_of_meldunek.append(card)
        if candidates_of_meldunek:
            score_meldunek = [card.value for card in candidates_of_meldunek]
            highest_score_of_meldunek = max(score_meldunek)
            for card in self.on_top:
                if card.suit==self.meldunek:
                    if card.value==highest_score_of_meldunek:
                        winner_index=self.on_top.index(card)
        else:
            score_suits = [card.value for card in candidates_of_suite]
            highest_score_of_suit= max(score_suits)
            for card in self.on_top:
                if card.suit == self.suit:
                    if card.value == highest_score_of_suit:
                        winner_index = self.on_top.index(card)
        return winner_index

    def count_up_points(self):
        score=0
        for card in self.on_top:
            score+=card.value
        return score

    def new_turn(self):
        self.suit=None
        self.on_top=[]

    def new_round(self):
        self.suit=None
        self.meldunek=None



class Game:
    def __init__(self):
        self.deck = Deck()
        self.players = [Player("Player 1"), Player("Player 2"), Player("Player 3")]
        self.player_order=self.players.copy()
        self.joker = Joker_hand('Default')
        self.table = Table('stolek')
        self.kto_zaczyna()
        self.standing_bid=0
        self.setup()

    def setup(self):
        choice = input("Do you want to (1) manually input cards or (2) deal them randomly? Enter 1 or 2: ")
        if choice == '1':
            self.input_cards_manually()
        elif choice == '2':
            self.deal_cards_randomly()
        else:
            print("Invalid choice, please enter 1 or 2.")
            self.setup()
    def kto_zaczyna(self):
        counter=random.randint(0,2)
        for person in self.players:
            person.lead_parameter=counter
            counter+=1
            counter=counter%3


    def is_it_over(self):
        for person in self.players:
            if person.score>=1000:
                print(f'{person.name} wins, game is over!')
                exit()

        return False


    def input_cards_manually(self): #should work fine with the joker, but a pain in the ass to use
        for player in self.players:
            print(f"Enter cards for {player.name} in the format 'rank of suit', e.g., '10 of Hearts'.")
            for _ in range(7):  # Assuming each player gets 7 cards
                card_input = input("Enter card: ").strip()
                rank, suit = card_input.split(' of ')
                if suit not in Deck.suits or rank not in Deck.ranks:
                    print("Invalid card, please enter again.")
                    continue
                value = Deck.values.get(rank, 0)
                card = Card(suit, rank, value)
                player.receive_cards([card])
            print(player)
        print(f"Enter cards for the joker in the format 'rank of suit', e.g., '10 of Hearts'.")
        for _ in range(3):
            card_input = input("Enter card: ").strip()
            rank, suit = card_input.split(' of ')
            if suit not in Deck.suits or rank not in Deck.ranks:
                print("Invalid card, please enter again.")
                continue
            value = Deck.values.get(rank, 0)
            card = Card(suit, rank, value)
            self.joker.composition.append(card)


    def deal_cards_randomly(self):
        for player in self.players:
            player.receive_cards(self.deck.deal(7))
        self.joker.receive_cards_joker(self.deck.deal(3))

        for player in self.players:
            print(player)
        print(self.joker.composition)

    def start_game(self):
        print("\nGame started! Here are the hands of the players:")
        for player in self.players:
            print(player)
        print(self.joker)
        for player in self.players:
            print(f'{player.name}\'s lead parameter is {player.lead_parameter}')

    def find_player_order(self):
        # Note: works correctly for 3 players but has iteration-while-modifying pattern, and can cause errors in the future
        for player in self.players:
            if player.lead_parameter!=0:
                print(player.lead_parameter)
                not_starting_player=self.player_order.pop(0)
                self.player_order.append(not_starting_player)
            elif player.lead_parameter==0:
                break

    def find_players_bidding(self):
        self.players_bidding=[]
        for player in self.player_order:
            if player.still_bidding==1:
                self.players_bidding.append(player)

    def find_player_order_based_on_previous_win(self):
        #same problem as find_player_order(self)
        for player in self.player_turn_order:
            if player.previous_turn_won!=1:
                not_starting_turn_player=self.player_turn_order.pop(0)
                self.player_turn_order.append(not_starting_turn_player)
            elif player.previous_turn_won==1:
                break



    def find_no_players_bidding(self):
        number_bidding=0
        for player in self.player_order:
            if player.still_bidding==1:
                number_bidding+=1
        return number_bidding

    def licytacja(self):
        turn = 0
        self.player_order[0].bid=100
        self.standing_bid=100
        self.find_players_bidding()
        print(self.players_bidding)
        while len(self.players_bidding)>1:
            if turn !=0:
                for player in self.players_bidding:
                    self.standing_bid=player.submit_bid(self.standing_bid, [item for item in self.players_bidding if item not in [player]])
                    number_in_game=self.find_no_players_bidding()
                    if number_in_game==1:
                        break

            else:
                self.players_bidding.pop(0)
                for player in self.players_bidding:
                    self.standing_bid=player.submit_bid(self.standing_bid, [item for item in self.players_bidding if item not in [player]])
                turn+=1
            self.find_players_bidding()
        print(f'Betting ended, the best bid is {self.standing_bid}')

    #def zero_player_order(self):
        #for player in self.players:
            #player.lead_parameter=0


    def find_starting_order_post_betting(self):
        self.player_turn_order = self.player_order.copy()
        for player in self.player_order:
            if player.bid!=self.standing_bid:
                not_starting_player=self.player_turn_order.pop(0)
                self.player_turn_order.append(not_starting_player)
                print(self.player_turn_order)
            elif player.bid==self.standing_bid:
                player.must_score=self.standing_bid
                print(self.player_turn_order)
                break

    def receive_joker_cards_and_prepare_giveaway(self):
        self.player_turn_order[0].hand.extend(self.joker.composition)
        self.players_for_giveaway = self.player_turn_order.copy()
        self.players_for_giveaway.pop(0)


    def give_away_cards(self):
        print(f"{self.player_turn_order[0].hand}")
        for player in self.players_for_giveaway:
            print(f"{self.player_turn_order[0].name} enter a card to give to {player.name} from your cards in the format 'rank of suit', e.g., '10 of Hearts'.")
            card_input = input("Enter card: ").strip()
            rank, suit = card_input.split(' of ')
            if suit not in Deck.suits or rank not in Deck.ranks:
                print("Invalid card, please enter again.")
                continue
            value = Deck.values.get(rank, 0)
            card = Card(suit, rank, value)
            player.receive_cards([card])
            self.player_turn_order[0].give_card(card)
        print(f"Additional cards have been given out")

    def turn(self):
        self.player_turn_order[0].play_card(mode=2, table=self.table)
        for player in self.player_turn_order[1:]:
            player.play_card(mode=2, table=self.table)
        print(self.table.on_top)
        print(self.table.suit)


    def post_turn_cleanup(self):
        self.player_turn_order[self.table.find_winning_card_index()].round_score+=self.table.count_up_points()
        for player in self.player_turn_order:
            player.seen_cards.extend(self.table.on_top)
            player.previous_turn_won=0
        self.player_turn_order[self.table.find_winning_card_index()].previous_turn_won=1
        self.find_player_order_based_on_previous_win()
        print(f'player winning the round is {self.player_turn_order[self.table.find_winning_card_index()]}')
        self.table.new_turn()

    def post_round_cleanup(self):
        for player in self.player_turn_order:
            player.player_cleanup_after_round()
        player_now_last=self.player_order.pop(0)
        self.player_order.append(player_now_last)
        self.table.new_round()
        self.deck = Deck()  # New deck
        self.joker.composition = []  # Clear joker
        self.deal_cards_randomly()

        #clean all of the needed parameters (table and players)

    def post_round_cleanup_bomb(self):
        for player in self.player_turn_order:
            player.player_cleanup_after_bomb()
        player_now_last = self.player_order.pop(0)
        self.player_order.append(player_now_last)
        self.table.new_round()
        self.deck = Deck()
        self.joker.composition = []
        self.deal_cards_randomly()

    def bomb_opportunity(self):
        bomb_outcome = self.player_turn_order[0].decide_bomb(self.player_turn_order,mode=2)
        if bomb_outcome:
            self.resolve_bomb()
            return bomb_outcome
        return bomb_outcome

    def resolve_bomb(self):
        half_score = -(-self.standing_bid // 2)  # Rounds up
        self.player_turn_order[0].score += 0
        for player in self.player_turn_order[1:]:
                player.score += half_score
        print(f"Bomba! {self.player_turn_order[0].name} gets 0, others get {half_score} each")









if __name__ == "__main__":
    game = Game()
    game.start_game()

    game.find_player_order()

    while not game.is_it_over():
        game.licytacja()
        game.find_starting_order_post_betting()
        game.receive_joker_cards_and_prepare_giveaway()
        game.give_away_cards()
        if not game.bomb_opportunity():
            for time in range(8):
                game.turn()
                game.post_turn_cleanup()
            game.post_round_cleanup()
        else:
            game.post_round_cleanup_bomb()
