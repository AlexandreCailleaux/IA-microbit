from neural import NeuralNetwork
from model_parametres import parameters

moyennes = parameters["moyennes"]
stds = parameters["stds"]
labels = parameters["labels"]

model = NeuralNetwork(6, 8, 5, parameters)


def normalization_formule(features, moyennes, stds):
    normalized = []

    for i in range(len(features)):
        if stds[i] == 0:
            valeur = 0
        else:
            valeur = (features[i] - moyennes[i]) / stds[i]

        normalized.append(valeur)

    return normalized


def predict(features):
    if len(features) != 6:
        raise ValueError("Le modele attend exactement 6 caracteristiques.")

    features_normalized = normalization_formule(
        features, moyennes, stds
    )

    probabilites, _, _ = model.forward(features_normalized)

    prediction = probabilites.index(max(probabilites))

    return labels[prediction], probabilites


