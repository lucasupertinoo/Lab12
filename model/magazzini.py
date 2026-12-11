from dataclasses import dataclass

@dataclass
class Magazzini:
    id: int
    nome: str
    citta: str

    def __eq__(self, other):
        return isinstance(other, Magazzini) and self.id == other.id

    def __str__(self):
        return f"[{self.id}] {self.nome}"

    def __repr__(self):
        return f"[{self.id}] {self.nome}"

    def __hash__(self) -> int:
        return hash(self.id)