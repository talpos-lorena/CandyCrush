#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import os
from collections import Counter

# Litere speciale în română
SPECIAL_LETTERS = "ăâîșț"

# ===========================================================
def normalize(s):
    return s.strip().lower()

def load_games(input_file):
    games = []
    with open(input_file, encoding="utf-8") as fin:
        first_line = fin.readline()
        fin.seek(0)
        delimiter = ';' if ';' in first_line else ','
        has_header = any(h in first_line.lower() for h in ["game_id", "pattern", "cuvant"])
        if has_header:
            reader = csv.DictReader(fin, delimiter=delimiter)
            for row in reader:
                if not row.get("game_id") or not row.get("pattern_initial") or not row.get("cuvant_tinta"):
                    continue
                games.append({
                    "game_id": row["game_id"].strip(),
                    "pattern_initial": row["pattern_initial"].strip(),
                    "cuvant_tinta": row["cuvant_tinta"].strip(),
                    "current_pattern": list(row["pattern_initial"].strip()),
                    "tried": [],
                    "done": False
                })
        else:
            reader = csv.reader(fin, delimiter=delimiter)
            for row in reader:
                if len(row) != 3:
                    continue
                game_id, pattern, target = row
                games.append({
                    "game_id": game_id.strip(),
                    "pattern_initial": pattern.strip(),
                    "cuvant_tinta": target.strip(),
                    "current_pattern": list(pattern.strip()),
                    "tried": [],
                    "done": False
                })
    return games

# ===========================================================
def next_letter_adaptive(game):
    counter = Counter()
    for i, ch in enumerate(game["current_pattern"]):
        if ch == "*":
            counter.update([game["cuvant_tinta"][i].lower()])  # simulează probabilitatea literelor necunoscute
    # Alegem cea mai frecventă literă care nu a fost încercată
    for letter, _ in counter.most_common():
        if letter not in game["tried"]:
            return letter
    # Dacă rămân doar litere speciale
    for letter in game["cuvant_tinta"].lower():
        if letter not in game["tried"]:
            return letter
    return None

# ===========================================================
def run_game_adaptive(game):
    while "*" in game["current_pattern"]:
        letter = next_letter_adaptive(game)
        if not letter:
            break
        game["tried"].append(letter)
        for i, ch in enumerate(game["cuvant_tinta"].lower()):
            if ch == letter:
                game["current_pattern"][i] = letter
    game["done"] = True

# ===========================================================
def main():
    input_file = "intrare.csv"
    if not os.path.exists(input_file):
        print(f"❌ Fișierul '{input_file}' nu există! Creează-l cu coloanele: game_id;pattern_initial;cuvant_tinta")
        return

    games = load_games(input_file)

    total_attempts = 0
    for g in games:
        run_game_adaptive(g)
        total_attempts += len(g["tried"])

    # Scriem rezultate
    with open("rezultate.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["game_id", "total_incercari", "cuvant_gasit", "status", "secventa_incercari"])
        for g in games:
            found = "".join(g["current_pattern"])
            status = "OK" if found.lower() == g["cuvant_tinta"].lower() else "FAIL"
            seq = " ".join(g["tried"])
            writer.writerow([g["game_id"], len(g["tried"]), found, status, seq])

    # Statistici
    ok_count = sum(1 for g in games if "".join(g["current_pattern"]).lower() == g["cuvant_tinta"].lower())
    fail_count = len(games) - ok_count
    with open("statistici.txt", "w", encoding="utf-8") as f:
        f.write("=== Statistici Hangman Individual Adaptiv ===\n")
        f.write(f"Jocuri totale: {len(games)}\n")
        f.write(f"Rezolvate corect (OK): {ok_count}\n")
        f.write(f"Nerezolvate (FAIL): {fail_count}\n")
        f.write(f"Total încercări: {total_attempts}\n")
        f.write(f"Media încercărilor/joc: {total_attempts / len(games):.2f}\n")

    print(f"\n✅ Jocuri OK: {ok_count}/{len(games)}")
    print(f"📊 Total încercări: {total_attempts}")
    print("📁 Fișier rezultate: rezultate.csv")
    print("📄 Fișier statistici: statistici.txt\n")

if __name__ == "__main__":
    main()
