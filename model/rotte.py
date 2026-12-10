from dataclasses import dataclass

@dataclass
class Rotte:
    id: int
    id_magazzino_1: int
    id_magazzino_2: int
    distanza: float
    tipo_strada: str
    peso: None

    def __eq__(self, other):
        return isinstance(other, Rotte) and self.id == other.id

    def __str__(self):
        return f"[{self.id}] {self.id_magazzino_1} - {self.id_magazzino_2}"

    def __repr__(self):
        return f"[{self.id}] {self.id_magazzino_1} - {self.id_magazzino_2}"

    def __hash__(self) -> int:
        return hash(self.id)