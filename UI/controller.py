import flet as ft
from UI.view import View
from model.model import Model


class Controller:
    def __init__(self, view: View, model: Model):
        self._view = view
        self._model = model

    def handle_grafo(self, e):
        """Callback per il pulsante 'Crea Grafo'."""
        if getattr(self._model, "G", None) is None:
            return

        try:
            anno = int(self._view.txt_anno.value)
        except ValueError:
            self._view.show_alert("Inserisci un numero valido per l'anno.")
            return
        if anno < 1950 or anno > 2024:
            self._view.show_alert("Anno fuori intervallo (1950-2024).")
            return

        self._model.build_weighted_graph(anno)
        self._view.lista_visualizzazione_1.controls.clear()
        self._view.lista_visualizzazione_1.controls.append(
            ft.Text(f"Grafo calcolato: {self._model.G.number_of_nodes()} nodi, {self._model.G.number_of_edges()} archi")
        )
        min_p, max_p = self._model.get_edges_weight_min_max()
        if min_p is None:
            self._view.lista_visualizzazione_1.controls.append(ft.Text("Nessuna rotta fino all'anno indicato."))
        else:
            self._view.lista_visualizzazione_1.controls.append(ft.Text(f"Peso min: {min_p:.2f}, Peso max: {max_p:.2f}"))
        self._view.page.update()

    def handle_conta_archi(self, e):
        """Callback per il pulsante 'Conta Archi'."""
        if getattr(self._model, "G", None) is None:
            return

        try:
            soglia = float(self._view.txt_soglia.value)
        except ValueError:
            self._view.show_alert("Inserisci un numero valido per la soglia.")
            return

        min_p, max_p = self._model.get_edges_weight_min_max()
        if min_p is None:
            self._view.show_alert("Crea prima il grafo.")
            return
        if soglia < min_p or soglia > max_p:
            self._view.show_alert(f"Soglia fuori range ({min_p:.2f}-{max_p:.2f})")
            return

        minori, maggiori = self._model.count_edges_by_threshold(soglia)
        self._view.lista_visualizzazione_2.controls.clear()
        self._view.lista_visualizzazione_2.controls.append(ft.Text(f"Archi < {soglia}: {minori}, Archi > {soglia}: {maggiori}"))
        self._view.page.update()


    def handle_cammino_minimo(self, e):
        self._view.lista_visualizzazione_3.controls.clear()

        # Prima pulisco la listview, poi controllo tutti i parametri soprattutto quelli in input dalla view
        # Poi chiamo la funzione del model che aveva dentro di sè la ricorsione e che ha dato il risultato finale
        # Faccio un controllo sul suo output e se è tutto apposto lo appendo. Per finire aggiorno la view

        # 1. controllo che il grafo esista
        if self._model.G.number_of_nodes() == 0:
            self._view.show_alert("Crea prima il grafo")
            return

        # 2. leggo e controllo la soglia (anche l'intervallo, come in Conta Archi)
        try:
            soglia = float(self._view.txt_soglia.value)
        except (TypeError, ValueError):
            self._view.show_alert("Inserisci una soglia numerica valida")
            return
        min_p, max_p = self._model.get_edges_weight_min_max()
        if soglia < min_p or soglia > max_p:
            self._view.show_alert(f"Soglia fuori range ({min_p:.2f}-{max_p:.2f})")
            return

        # 3. chiamo il Model
        cammino = self._model.cerca_cammino_minimo(soglia)

        # 4. mostro il risultato: un arco per riga, con il peso
        if len(cammino) == 0:
            self._view.lista_visualizzazione_3.controls.append(
                ft.Text("Nessun cammino valido con questi vincoli"))
        else:
            self._view.lista_visualizzazione_3.controls.append(ft.Text("Cammino minimo:"))
            for i in range(len(cammino) - 1):
                u, v = cammino[i], cammino[i + 1]   # Prendo un nodo e il suo successivo collegato
                peso = self._model.G[u][v]["peso"]
                m1 = self._model.id_map[u]
                m2 = self._model.id_map[v]
                self._view.lista_visualizzazione_3.controls.append(
                    ft.Text(f"{m1} --> {m2} [peso: {peso:.2f}]"))

        self._view.update()





