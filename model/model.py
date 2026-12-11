import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.G = nx.Graph()

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """

        rotte = DAO.get_rotte(year)
        self.G.clear()  # Prima cosa pulisco il grafo

        if rotte is None:
            return

        id_mag_validi = set()
        for r in rotte:
            id_mag_validi.add(r.id_magazzino_1)
            id_mag_validi.add(r.id_magazzino_2)

        if id_mag_validi is None:
            return

        mappa_id_magazzini = {m: m for m in id_mag_validi}
        for magazzino in id_mag_validi:
            if magazzino not in self.G:
                self.G.add_node(magazzino)

        for rotta in rotte:
            m1 = mappa_id_magazzini.get(rotta.id_magazzino_1)
            m2 = mappa_id_magazzini.get(rotta.id_magazzino_2)
            peso = rotta.peso
            if m1 is not None and m2 is not None and peso is not None:
                self.G.add_edge(m1, m2, peso=peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        if self.G.number_of_edges() == 0:
            return None, None

        arco_min = min(self.G.edges(data=True), key=lambda e: e[2]["peso"])
        arco_max = max(self.G.edges(data=True), key=lambda e: e[2]["peso"])

        return arco_min[2]["peso"], arco_max[2]["peso"]

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        archi = self.G.edges(data=True)
        if self.G.number_of_edges() == 0:
            return None, None

        minori = 0
        maggiori = 0
        for arco in archi:
            if arco[2]["peso"] < soglia:
                minori += 1
            elif arco[2]["peso"] > soglia:
                maggiori += 1

        return minori, maggiori

    def get_nodes(self, anno):
        return list(self.G.nodes())

    def cerca_cammino_minimo(self, soglia):
        # Nel model facciamo la ricerca ricorsiva: bene mettere un metodo e dentro questo metodo metterne un altro che fa la ricorsione

        # Facciamo subito i controlli e inizializziamo le strutture utili
        if self.G.number_of_edges() == 0:
            return []

        best_path = []
        best_peso = float("inf")    # Modo per dire numero infinito

        def ricorsione(parziale, peso_corrente):
            nonlocal best_path, best_peso   # Sono esterni

            if peso_corrente >= best_peso:
                return
            # Se gli do un gruppo di archi che pesa di più lo tolgo subito dato che non può più essere il minimo

            # Se salto qua sotto, di sicuro ho un peso minore del minimo attuale

            ultimo = parziale[-1]
            # Almeno 3 nodi => almeno 2 archi
            if len(parziale) >= 3: # Guardo se sono arrivato in fondo e guardo i vincoli
                best_peso = peso_corrente
                best_path = list(parziale)  # copia indipendente
                return

            for vicino in self.G.neighbors(ultimo):
                if vicino in parziale:
                    continue    # Parziale contiene già tutti i nodi esplorati: se il vicino è già lì allora non lo conto più
                peso_arco = self.G[ultimo][vicino].get("peso")
                if peso_arco is not None and peso_arco <= soglia:    # Controllo che superi la soglia
                    parziale.append(vicino) # Lo visito
                    ricorsione(parziale, peso_corrente + peso_arco)     # Ricorro
                    parziale.pop()  # Backtracking

        for nodo in self.G.nodes():
            ricorsione([nodo], 0)
        return best_path

    """
    La ricorsione esplora un ALBERO DI SCELTE. Parto da un nodo e, a ogni passo,
    provo ad allungare il cammino con ciascun vicino possibile. Ogni chiamata
    della funzione ricorsiva rappresenta UN cammino parziale e fa sempre le
    stesse cose, nello stesso ordine:

        1. POTATURA      -> questo cammino può ancora vincere? Se no: return
        2. FINE?         -> è una soluzione completa? Se sì: la confronto con la
                            migliore, salvo una COPIA, e (di solito) return
        3. ESPANSIONE    -> for su tutte le scelte possibili:
                              - scelta che viola un vincolo -> continue
                              - altrimenti: append -> ricorsione -> pop

    ATTENZIONE: un "return" NON ferma tutta la ricorsione, ferma solo QUESTA
    chiamata (questo ramo). Si torna al livello di sopra, che prosegue il suo
    for con la scelta successiva. Tutto finisce da solo quando ogni ramo è
    stato esplorato.

    DUE MODI DIVERSI DI "BUTTARE VIA"
    ---------------------------------
    - VINCOLO violato  : la consegna non lo permette (nodo già visitato,
                         peso <= soglia...). Si controlla nel for, con continue.
    - POTATURA         : il cammino è valido ma non può più battere il migliore.
                         Si controlla in cima, con return. È solo un'ottimizzazione:
                         togliendola il risultato è identico, solo più lento.
                         Vale SOLO per il MINIMO con pesi positivi.

    PRIMA DI SCRIVERE: LEGGI LA CONSEGNA E RISPONDI A QUESTE DOMANDE
    -----------------------------------------------------------------
        a) Cerco il MINIMO o il MASSIMO?
             min -> best = float("inf"),  aggiorno se val < best,  potatura sì
             max -> best = float("-inf"), aggiorno se val > best,  potatura NO
        b) Quando una soluzione è completa?
             arrivo a un nodo dato / lunghezza k / ogni cammino è candidato
        c) Vincoli sulla soluzione finale?   (es. almeno 2 archi -> len >= 3)
        d) Vincoli sulla singola scelta?     (es. nodo non ripetuto, peso > S)
        e) Da dove parto?                    (nodo dato / tutti i nodi)

    PEZZI CHE NON CAMBIANO MAI
    --------------------------
    - nonlocal best_path, best_peso   (oppure self.__best... nel Model)
    - best_path = list(parziale)      -> COPIA! parziale verrà modificata dai pop
    - parziale.append(x) / ricorsione(...) / parziale.pop()
    - if vicino in parziale: continue  -> senza, nei cicli A-B-A-B... la
                                           ricorsione non finisce mai (RecursionError)

    Nel Model sostituisci G con self.G e "peso" con il nome dell'attributo
    degli archi usato nell'esercizio.
    """



