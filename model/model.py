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

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO
