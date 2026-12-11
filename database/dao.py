from database.DB_connect import DBConnect
from model.rotte import Rotte
from model.magazzini import Magazzini

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # Definisco questo nuovo staticmethod per poterlo chiamare agilmente a riga 76
    @staticmethod
    def coefficiente(tipo_strada):
        if tipo_strada == "autostrada":
            return 1
        elif tipo_strada == "statale":
            return 1.5
        elif tipo_strada == "sterrata":
            return 2
        return 1

    @staticmethod
    def get_magazzini() -> list[Magazzini] | None:

        cnx = DBConnect.get_connection()
        result = []

        if cnx is None:
            print("❌ Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True)
        query = """SELECT id, nome, citta
                   FROM magazzino"""

        try:
            cursor.execute(query)
            for row in cursor:
                stazione = Magazzini(
                    id=row["id"],
                    nome=row["nome"],
                    citta=row["citta"]
                )
                result.append(stazione)
        except Exception as e:
            print(f"Errore durante la query get_stazioni: {e}")
            result = None
        finally:
            cursor.close()
            cnx.close()

        return result


    @staticmethod
    def get_rotte(anno) -> list[Rotte] | None:

        cnx = DBConnect.get_connection()
        result = []

        if cnx is None:
            print("❌ Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True)
        query = """SELECT id, id_magazzino1, id_magazzino2, distanza, tipo_strada
                   FROM rotta
                   WHERE anno <= %s"""

        try:
            cursor.execute(query, (anno,))
            for row in cursor:
                stazione = Rotte(
                    id=row["id"],
                    id_magazzino_1=row["id_magazzino1"],
                    id_magazzino_2=row["id_magazzino2"],
                    distanza=row["distanza"],
                    tipo_strada=row["tipo_strada"],
                    peso=(float(row["distanza"]) * DAO.coefficiente(row["tipo_strada"]))
                )
                result.append(stazione)
        except Exception as e:
            print(f"Errore durante la query get_stazioni: {e}")
            result = None
        finally:
            cursor.close()
            cnx.close()

        return result
