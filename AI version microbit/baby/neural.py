
import math

class NeuralNetwork:
    def __init__(self, input_size, hidden_size, output_size, parametres=None):
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size

        self.weights_input_hidden = parametres["weights_input_hidden"]
        self.biais_hidden = parametres["biais_hidden"]
        self.weights_hidden_output = parametres["weights_hidden_output"]
        self.biais_output = parametres["biais_output"]

    def relu(self, x):
        return max(x, 0)

    def neurone(self, inputs, weights, biais):
        somme = 0
        for i in range(len(inputs)):
            somme += inputs[i] * weights[i]

        resultat = somme + biais
        return resultat, self.relu(resultat)

    def neurones_caches(self, inputs):
        avant_relu = []
        apres_relu = []

        for i in range(self.hidden_size):
            resultat, relu_resultat = self.neurone(
                inputs,
                self.weights_input_hidden[i],
                self.biais_hidden[i]
            )
            avant_relu.append(resultat)
            apres_relu.append(relu_resultat)

        return avant_relu, apres_relu

    def softmax(self, outputs):
        maximum = max(outputs)
        exponentielles = []

        for output in outputs:
            exponentielles.append(math.exp(output - maximum))

        total = sum(exponentielles)

        return [valeur / total for valeur in exponentielles]

    def neurones_sortie(self, inputs):
        resultats = []

        for i in range(self.output_size):
            somme = 0

            for j in range(self.hidden_size):
                somme += inputs[j] * self.weights_hidden_output[i][j]

            resultats.append(somme + self.biais_output[i])

        return self.softmax(resultats)

    def forward(self, inputs):
        avant_relu, apres_relu = self.neurones_caches(inputs)
        probabilites = self.neurones_sortie(apres_relu)

        return probabilites, avant_relu, apres_relu
