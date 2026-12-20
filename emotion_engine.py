"""Milo's terminal simulator for Fedora. Run with --demo for fast idle changes.
Import EmotionEngine into a chat loop and call react("chat") on user input.
Read state() periodically. The returned cues describe actions only.
"""
import argparse
import random
import select
import sys
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Reaction:
    mood: str
    cue: str


MAX_SECONDS = 5
NORMAL = Reaction("Normal", "Blink gently")

# Each event has a temporary reaction and duration in seconds.
EVENTS = {
    "hand": (Reaction("Shy", "Lower head and peek up"), 3),
    "touch": (Reaction("Happy", "Smile and wiggle"), 5),
    "clap": (Reaction("Surprised", "Open eyes wide"), 2),
    "music": (Reaction("Dancing", "Bounce to the beat"), 5),
    "near": (Reaction("Excited", "Wave and request a safe approach"), 5),
    "chat": (Reaction("Attentive", "Look up and listen"), 4),
    "impact": (Reaction("Angry", "Frown and stay still"), 4),
}

# Check the longest elapsed interval first.
IDLE = [
    (900, Reaction("Sleeping", "Close eyes and rest")),
    (600, Reaction("Sleepy", "Yawn and blink slowly")),
    (300, Reaction("Calm", "Settle down and watch quietly")),
    (240, Reaction("Sad", "Droop ears briefly")),
    (120, Reaction("Curious", "Look around")),
    (60, Reaction("Energetic", "Do a little solo dance")),
]
LOW = Reaction("Sleepy", "Low battery. Rest and blink slowly")


class EmotionEngine:
    def __init__(self, clock=time.monotonic, demo=False, chance=random.random):
        self.clock = clock
        self.chance = chance
        self.speed = 60 if demo else 1
        self.battery = 100
        self.last_input = clock()
        self.until = self.last_input
        self.active = None

    def set_battery(self, percent):
        if not 0 <= percent <= 100:
            raise ValueError("Battery must be between 0 and 100.")
        now = self.clock()
        if self.battery > 15 >= percent:
            # Repeated battery readings must not restart the sleepy animation.
            already_sleepy = self.state().mood == LOW.mood
            self.active = LOW
            self.until = now if already_sleepy else now + MAX_SECONDS
        elif self.battery <= 15 < percent:
            self.active = None
            self.last_input = now
        self.battery = percent
        return self.state()

    def react(self, event):
        if event not in EVENTS:
            raise ValueError("Unknown event. Type help for commands.")
        now = self.clock()
        if self.battery <= 15:
            return self.state()
        reaction, seconds = EVENTS[event]
        # Repeating an event during a reaction cannot stretch its duration.
        if self.active and now < self.until and self.active.mood == reaction.mood:
            return self.active
        self.last_input = now
        self.active = reaction
        if event == "impact" and self.chance() < 0.3:
            self.active = Reaction("Angry", "Frown and give a cartoon growl")
        self.until = now + min(seconds, MAX_SECONDS)
        return self.active

    def state(self):
        now = self.clock()
        if self.active and now < self.until:
            return self.active
        if self.battery <= 15:
            return Reaction("Normal", "Low battery. Movement paused")
        # Demo mode speeds up the wait between cues. Durations use real seconds.
        elapsed = now - self.last_input
        for threshold, result in IDLE:
            age = elapsed - threshold / self.speed
            if age >= 0:
                return result if age < MAX_SECONDS else NORMAL
        return NORMAL


def main():
    parser = argparse.ArgumentParser(description="Milo | simulated reactions")
    parser.add_argument("--demo", action="store_true", help="1 second = 1 idle minute")
    engine = EmotionEngine(demo=parser.parse_args().demo)
    help_text = "Commands: " + ", ".join(EVENTS) + ", battery 10, battery 100, status, help, exit"
    print("Milo | terminal demo | idle speed", engine.speed, "x")
    print(help_text)
    previous = None
    while True:
        current = engine.state()
        if current != previous:
            print(f"Milo [{engine.battery}%] {current.mood} — {current.cue}", flush=True)
            previous = current
        # Poll without blocking so Milo changes mood while the keyboard is idle.
        if not select.select([sys.stdin], [], [], 0.2)[0]:
            continue
        line = sys.stdin.readline()
        command = line.strip().lower()
        if not line or command in ("exit", "quit"):
            break
        if not command:
            continue
        try:
            if command == "help":
                print(help_text)
            elif command.split()[0] == "battery":
                engine.set_battery(int(command.partition(" ")[2]))
            elif command != "status":
                engine.react(command)
            previous = None
        except ValueError as error:
            print("Try battery 10 or battery 100." if command.startswith("battery") else error)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Goodnight!")
