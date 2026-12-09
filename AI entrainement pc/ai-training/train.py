
import csv
import statistics
import math 
import random
import os
import json
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from baby.neural import NeuralNetwork
sequence = {}
def sequence_inisialisation():
    global sequence
    with open("dataset/synthetic.csv", "r") as file:
        reader = csv.DictReader(file)
        for ligne in reader:
            sequence_id = ligne["sequence_id"]
            if sequence_id not in sequence:
                sequence[sequence_id] = []
            sequence[sequence_id].append(ligne)

def sequence_calculation(sequence, position):
    sound_items = []
    mouvements_items = []
    all_items = []
    def cal_sound():
        sounds = []
        for i in sequence[position]:
            sounds.append(int(i["sound"]))
        sound_moyenne = sum(sounds) / len(sounds)
        sound_max = max(sounds)
        sound_std = statistics.pstdev(sounds)
        sound_trend = sounds[-1] - sounds[0]
        return [sound_moyenne, sound_max, sound_std, sound_trend]

    def cal_acce(): 
        x = []
        y = []
        z = []
        for i in sequence[position]:
            x.append(float(i["x"]))
            y.append(float(i["y"]))
            z.append(float(i["z"]))
        acceleration_value = []
        mouvements = []
        for i in range(len(x)):
            acceleration_value.append(math.sqrt(x[i]**2 + y[i]**2 + z[i]**2))
        for i in range(len(acceleration_value) - 1):
            mouvements.append(abs(acceleration_value[i + 1] - acceleration_value[i]))
        acceleration_moyenne = sum(mouvements) / len(mouvements)
        acceleration_max = max(mouvements)
        return [acceleration_moyenne, acceleration_max]


    sound_items = cal_sound()
    mouvements_items = cal_acce()
    all_items = sound_items + mouvements_items
    return all_items


def create_dataset():
    X = []
    y = []
    for position in sequence: 
        mesure = sequence_calculation(sequence, position)
        etat = sequence[position][0]["label"]
        X.append(mesure)
        y.append(etat)
    return X, y



def normalization_moyenne_et_std(X):
    moyennes = []
    stds = []
    for colonne in zip(*X):
        moyenne = sum(colonne) / len(colonne)
        std = statistics.pstdev(colonne)
        moyennes.append(moyenne)
        stds.append(std)
    return moyennes, stds

def normalization_formule(X, moyennes, stds):
    X_normalized = []
    for ligne in X:
        ligne_normalized = []
        for i in range(len(ligne)):
            if stds[i] == 0:
                normalization = 0
            else:
                normalization = (ligne[i] - moyennes[i]) / stds[i]
            ligne_normalized.append(normalization)
        X_normalized.append(ligne_normalized)
    return X_normalized

def encodage_etats(y):
    etats = {"PROGRESSIVE": 0, "MOVEMENT": 1, "DISTURBANCE": 2, "CALM": 3, "NOISY": 4}
    etats_liste = []
    for etat in y:
        if etat in etats:
            etats_liste.append(etats[etat])
        else:
            raise ValueError("Erreur dans l'encodage des etats, etat non reconnu")
    return etats_liste

def separation_datasets(X, y):
    random.seed(404)
    randomization = list(zip(X, y))
    random.shuffle(randomization)
    entrainement = randomization[:800]
    test = randomization[800:]
    X_entrainement = [x for x,y in entrainement]
    y_entrainement = [y for x,y in entrainement]
    X_test = [x for x,y in test]
    y_test = [y for x,y in test]
    return X_entrainement, y_entrainement, X_test, y_test


def cross_entropy(predictions, target): 
    bonne_reponse = predictions[target]
    if bonne_reponse == 0:
        bonne_reponse = 10**(-15)
    loss = math.log(bonne_reponse)
    loss *= -1
    return loss

    

sequence_inisialisation()
X, y = create_dataset()
y_encoder = encodage_etats(y)
X_entrainement, y_entrainement, X_test, y_test = separation_datasets(X,y_encoder)
moyennes, stds = normalization_moyenne_et_std(X_entrainement)
X_entrainement_normalized =  normalization_formule(X_entrainement, moyennes, stds)
X_test_normalized = normalization_formule(X_test, moyennes, stds)

model = NeuralNetwork(6, 8, 5)

learning_rate = 0.01
iterations = 800

for iteration in range(iterations):
    total_loss = 0

    for i in range(len(X_entrainement_normalized)):
        inputs = X_entrainement_normalized[i]
        target = y_entrainement[i]

        prediction = model.backpropagation(
            inputs,
            target,
            learning_rate
        )

        loss = cross_entropy(prediction, target)
        total_loss += loss

    moyenne_loss = total_loss / len(X_entrainement_normalized)

    if (iteration + 1) % 50 == 0:
        print(f"Iteration {iteration + 1}/{iterations} - Loss: {moyenne_loss:.4f}")



correct_predictions = 0

for i in range(len(X_test_normalized)):
    inputs = X_test_normalized[i]
    target = y_test[i]

    prediction, _, _ = model.forward(inputs)

    predicted_class = prediction.index(max(prediction))

    if predicted_class == target:
        correct_predictions += 1

accuracy = (correct_predictions / len(X_test_normalized)) * 100

print(f"Accuracy: {accuracy:.2f}%")
print(f"Correct predictions: {correct_predictions}/{len(X_test_normalized)}")




parameters = {
    "weights_input_hidden": model.weights_input_hidden,
    "biais_hidden": model.biais_hidden,
    "weights_hidden_output": model.weights_hidden_output,
    "biais_output": model.biais_output,
    "moyennes": moyennes,
    "stds": stds,
    "labels": [
        "PROGRESSIVE",
        "MOVEMENT",
        "DISTURBANCE",
        "CALM",
        "NOISY"
    ]
}

with open("ai-training/model.json", "w") as file:
    json.dump(parameters, file, indent=4)

print("Modele exporte avec succes !")