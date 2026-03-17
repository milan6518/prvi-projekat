import json
import random
import sys
import tty
import termios
import time
from copy import deepcopy
import shutil

MIN_EPSILON = 0.15
EPSILON_DECAY_RATE = 0.995
SCORE_MULTIPLIER = 8.0
SCORE_DIVIDER= 0.5

def wait_for_key(*args, sleep_time = 0.05):

    def getch():
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return ch
    
    while True:
        key = getch()
        if args == () or key in args:
            return key
        time.sleep(sleep_time)

def return_word_translation(word, dict):
    part = "not seen"
    if dict["seen"].get(word) != None:
        part = "seen"
    return dict[part][word]["word translation"]



def pick_word(dict):
    if random.uniform(0,1) < dict["epsilon"]:
        score_sum = sum([x["score"] for x in dict["not seen"].values()])
        probs = [value["score"]/score_sum for _, value in dict["not seen"].items()]
        words = [key for key, _ in dict["not seen"].items()]
        word = random.choices(words, weights= probs, k=1)[0]
        dict["seen"][word] = dict["not seen"][word]
        del dict["not seen"][word]
        return word
    score_sum = sum([x["score"] for x in dict["seen"].values()])
    probs = [value["score"]/score_sum for _, value in dict["seen"].items()]
    words = [key for key, _ in dict["seen"].items()]
    return random.choices(words, weights= probs, k=1)[0]

        

def update_score(word, dict, key):
    k = SCORE_MULTIPLIER if key == "n" else SCORE_DIVIDER
    if dict["seen"].get(word) != None:
        dict["seen"][word]["score"] *= k
    else:
        dict["not seen"][word]["score"] *= k



with open("progress.json", "r", encoding="utf-8") as file:
    dict = json.load(file)

while(True):
    word = pick_word(dict)
    word_translation = return_word_translation(word, dict)
    print("\033c", end="")
    print(
        f"""
WORD: {word}

TRANSLATION: {word_translation}

Instructions:
  [y] - I know this word
  [n] - I don't know this word 
  [r] - Restart progress 
  [q] - Save and exit"""
    )

    dict["epsilon"]= max(MIN_EPSILON, EPSILON_DECAY_RATE*dict["epsilon"])
    key = wait_for_key("y", "n", "q", "r")
    print("\033c", end="")
    print("Loading...")
    
    if key == "r":
        print("\033c", end="")
        if input("Are you sure that you want to restart progress? [Yes]: ") == "Yes":
            shutil.copyfile("data.json", "progress.json")
            print("Restarted progress and quitting the game...")
            quit()



    if key == "q":
        print("\033c", end="")
        with open("progress.json", "w") as file:
            json.dump(dict, file, ensure_ascii=False, indent=4)
        quit()

    else:
        update_score(word, dict, key)