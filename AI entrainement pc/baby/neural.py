import random
import math
class NeuralNetwork:
    def __init__(self, input_size, hidden_size, output_size, parametres=None):
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size
        if parametres is None:
            self.weights_input_hidden = [                               # Des entrees aux neurones caches (liste contenant 8 liste de 6 poids aleatoire entre -0,5 et 0,5)
                [random.uniform(-0.5, 0.5) for _ in range(input_size)]
                for _ in range(hidden_size)
            ]
            self.biais_hidden = [0.0 for _ in range(hidden_size)]        # Liste de 8 biais defini a 0 par defaut
            self.weights_hidden_output = [                              # Des neurones caches aux neurones de sortie (liste contenant 5 liste de 8 poids aleatoire entre -0,5 et 0,5)
                [random.uniform(-0.5, 0.5) for _ in range(hidden_size)]
                for _ in range(output_size)
            ]
            self.biais_output = [0.0 for _ in range(output_size)]       # Liste de 5 biais defini a 0 par defaut
        else:
              
            self.weights_input_hidden = parametres["weights_input_hidden"]
            self.biais_hidden = parametres["biais_hidden"]
            self.weights_hidden_output = parametres["weights_hidden_output"]
            self.biais_output = parametres["biais_output"]

    def relu(self, x):                                          # Methode applicant relu (si negatif 0 , si positif rien ne change)
        x = max(x, 0)
        return x

    def neurone(self, inputs, weights, biais):                  # Methode appliquant la formule d'un neurone unique avec relu (Permet d'obtenir un nombre unique qui varie en fonction du biais et du poids permettant le calcul de probabilite avec softmax)
        multi_resultat = []
        for i, input in enumerate(inputs): 
            multi_resultat.append(input * weights[i])
        somme_resultat = sum(multi_resultat)
        final_resultat = somme_resultat + biais
        relu_resultat = self.relu(final_resultat)
        return final_resultat, relu_resultat

    def neurones_caches(self, inputs):                          # Methode attribuant a chaque neurone cache defini par self.hidden_size (nombre de neurone cache) sa valeur cacule par la methode neurone et renvoie une liste des resulats de chaque neurone
        resultats_avant_relu = []
        resultats_apres_relu = []
        for i in range(self.hidden_size):
            final_resultat, relu_resultat = self.neurone(
                inputs,
                self.weights_input_hidden[i],
                self.biais_hidden[i]
            )
            resultats_avant_relu.append(final_resultat)
            resultats_apres_relu.append(relu_resultat)
        return resultats_avant_relu, resultats_apres_relu

    def softmax(self, outputs): 
        maximum = max(outputs)                                # Methode permettant de calculer la probabilite de chaque evenement grace a la fonction mathematique softmax grace au exponentielle pour avoir un total de 100% tout pile 
        exponentielles = []
        for output in outputs:
            exponentielle = math.exp(output - maximum)        # - maximum car erreur de memoire dans les test exponentielle trop grande
            exponentielles.append(exponentielle)
        somme_exponentielles = sum(exponentielles)
        probabilites = []
        for i in range(len(exponentielles)):
            probabilite = exponentielles[i] / somme_exponentielles
            probabilites.append(probabilite)
        return probabilites

    def neurones_sortie(self, inputs):                          # Methode calculant 5 probabilite 1 par evenement en fonction des sorties des neurones caches et des poids et biais 
        resultats = []
        for neurone_sortie in range(self.output_size):
            mutli_poids = []
            for i in range(len(self.weights_hidden_output[neurone_sortie])):
                mutli_poids.append(inputs[i] * self.weights_hidden_output[neurone_sortie][i])
            somme_mutli = sum(mutli_poids)
            resultat = somme_mutli + self.biais_output[neurone_sortie]
            resultats.append(resultat)
        probabilites = self.softmax(resultats)
        return probabilites

    def forward(self, inputs):                                  # Methode permettant de faire passer les informations entre les neurones caches et de sortie et retourne les probabilite des 5 etats possible 
        resultats_avant_relu, resultats_apres_relu = self.neurones_caches(inputs)
        neurone_sortie = self.neurones_sortie(resultats_apres_relu)
        return neurone_sortie, resultats_avant_relu, resultats_apres_relu

    def output_erreur(self, prediction, target):
            erreur_liste = []
            for i, prediction in enumerate(prediction):
                verification = 1 if i == target else 0
                erreur = prediction - verification
                erreur_liste.append(erreur)
            return erreur_liste

    def hidden_erreur(self, output_erreur, resultat_avant_relu): # Methode permettant de calculer l'influence de chaques neurones caches dans l'erreur finale grace aux poids relier a chaque neurone cache, si le resultat avant relu est positif on prend en compte l'erreur dans le cas contraire non
        erreur_liste = []
        for neurone in range(self.hidden_size): 
            somme_final = 0
            if resultat_avant_relu[neurone] > 0:
                for erreur in range(len(output_erreur)):
                    somme = output_erreur[erreur] * self.weights_hidden_output[erreur][neurone]
                    somme_final += somme
                erreur_liste.append(somme_final)
            else:
                erreur_liste.append(0)
        return erreur_liste

    def gradients_hidden_output(self, output_erreur, hidden_output): # Methode calculant quelle modification il faut apporter aux poids pour reduire au maximum les erreurs par la suite (erreurs des neurones de sortie * sortie des neurones caches)
        gradients_liste = []
        for neurone_sortie in range(self.output_size): 
            gradients = []
            for neurone_cache in range(self.hidden_size): 
                gradient = output_erreur[neurone_sortie] * hidden_output[neurone_cache]
                gradients.append(gradient)
            gradients_liste.append(gradients)
        return gradients_liste

    def gradients_input_hidden(self, hidden_erreur, inputs):        # Methode calculant le gradient des poids des entrees aux neurones caches  (regarder gradients_hidden_output pour connaitre l'utilite d'un gradient)(dans ce cas gradient = erreur du neurone cache * l'entree)  
            gradients_liste = []
            for neurone_cache in range(self.hidden_size): 
                gradients = []
                for neurone_input in range(self.input_size): 
                    gradient = hidden_erreur[neurone_cache] * inputs[neurone_input]
                    gradients.append(gradient)
                gradients_liste.append(gradients)
            return gradients_liste

    def gradients_output_biais(self, output_erreur):                 # Methode calculant le gradient du biais de chaque neurone de sortie (regarder gradients_hidden_output pour connaitre l'utilite d'un gradient)(dans ce cas gradient = erreur du neurone de sortie)
        gradients_liste = []
        for neurone_sortie in range(self.output_size): 
            erreur = output_erreur[neurone_sortie]
            gradients_liste.append(erreur)
        return gradients_liste

    def gradients_hidden_biais(self, hidden_erreur):                 # Methode calculant le gradient biais de chaque neurone cache (regarder gradients_hidden_output pour connaitre l'utilite d'un gradient)(dans ce cas gradient = erreur du neurone cache)  
        gradients_liste = []
        for neurone_cache in range(self.hidden_size): 
            erreur = hidden_erreur[neurone_cache]
            gradients_liste.append(erreur)
        return gradients_liste


    def update_weights(self, weights, gradients, learning_rate):    # Methode permettant de mettre a jour les poids (avec les gradients) dans les listes directement avec un taux d'apprentisage pour definir la vitesse d'apprentisage (a quelle point on change le poids a chaque iteration)
        for liste in range(len(weights)): 
            for weight in range(len(weights[liste])): 
                new_weight = weights[liste][weight] - learning_rate * gradients[liste][weight]
                weights[liste][weight] = new_weight

    def update_biais(self, biais, gradients, learning_rate):
        for biai in range(len(biais)): 
            new_biais = biais[biai] - learning_rate * gradients[biai]
            biais[biai] = new_biais

    def backpropagation(self, inputs, target, learning_rate):       # Methode permettant de realiser une iteration du reseau de neuronne 
        prediction, resultats_avant_relu, resultats_apres_relu = self.forward(inputs)
        erreur_output = self.output_erreur(prediction, target)
        erreur_hidden = self.hidden_erreur(erreur_output, resultats_avant_relu)
        gradient_hidden_output = self.gradients_hidden_output(erreur_output, resultats_apres_relu)
        gradient_input_hidden = self.gradients_input_hidden(erreur_hidden,  inputs)
        gradient_outputs_biais = self.gradients_output_biais(erreur_output)
        gradient_hidden_biais = self.gradients_hidden_biais(erreur_hidden)
        self.update_weights(self.weights_hidden_output, gradient_hidden_output, learning_rate)
        self.update_weights(self.weights_input_hidden, gradient_input_hidden, learning_rate)
        self.update_biais(self.biais_output, gradient_outputs_biais, learning_rate)
        self.update_biais(self.biais_hidden, gradient_hidden_biais, learning_rate)
        return prediction




    





