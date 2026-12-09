import math


def calculate_features(measures):
    sounds = []
    acceleration_values = []

    for sound, x, y, z in measures:
        sounds.append(sound)

        acceleration = math.sqrt(x**2 + y**2 + z**2)
        acceleration_values.append(acceleration)

    sound_mean = sum(sounds) / len(sounds)
    sound_max = max(sounds)

    variance = sum(
        (sound - sound_mean) ** 2 for sound in sounds
    ) / len(sounds)

    sound_std = math.sqrt(variance)
    sound_trend = sounds[-1] - sounds[0]

    
    movements = []

    for i in range(len(acceleration_values) - 1):
        difference = abs(
            acceleration_values[i + 1] - acceleration_values[i]
        )
        movements.append(difference)

    movement_mean = sum(movements) / len(movements)
    movement_max = max(movements)

    return [
        sound_mean,
        sound_max,
        sound_std,
        sound_trend,
        movement_mean,
        movement_max
    ]
