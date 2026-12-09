# generation du dataset artificellement et non des valeurs mesuree reelement 
# generer integralement par intelligence artificielle 

import csv
import random
import os



SAMPLES = 1000
WINDOW_SIZE = 10

SITUATIONS = {
    "CALM": {
        "sound": (5, 35),
        "movement": (0, 20)
    },
    "NOISY": {
        "sound": (100, 220),
        "movement": (0, 20)
    },
    "MOVEMENT": {
        "sound": (5, 50),
        "movement": (100, 350)
    },
    "DISTURBANCE": {
        "sound": (90, 220),
        "movement": (100, 350)
    },
    "PROGRESSIVE": {
        "sound": (10, 180),
        "movement": (10, 250)
    }
}


def generate_sequence(label):
    profile = SITUATIONS[label]

    sequence = []
    x, y, z = 0, 0, 1000

    for i in range(WINDOW_SIZE):
        progress = i / (WINDOW_SIZE - 1)

        sound = random.randint(*profile["sound"])
        movement = random.uniform(*profile["movement"])

        if label == "PROGRESSIVE":
            sound = int(10 + sound * progress)
            movement *= progress

        x += random.uniform(-movement / 3, movement / 3)
        y += random.uniform(-movement / 3, movement / 3)
        z = 1000 + random.uniform(-movement / 3, movement / 3)

        x = max(-1000, min(1000, x))
        y = max(-1000, min(1000, y))

        sequence.append([
            sound,
            round(x, 2),
            round(y, 2),
            round(z, 2)
        ])

    return sequence


def generate_dataset():
    os.makedirs("dataset", exist_ok=True)

    with open("dataset/synthetic.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "sequence_id", "step",
            "sound", "x", "y", "z", "label"
        ])

        for sequence_id in range(SAMPLES):
            label = random.choice(list(SITUATIONS))
            sequence = generate_sequence(label)

            for step, values in enumerate(sequence):
                writer.writerow([
                    sequence_id, step, *values, label
                ])

    print(f"{SAMPLES} sequences generated.")


if __name__ == "__main__":
    generate_dataset()
