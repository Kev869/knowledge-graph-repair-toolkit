import pandas as pd
from rdflib import Graph, Namespace, RDF

df = pd.read_excel("./data/player_data800.xlsx")

g = Graph()

EX = Namespace("http://example.org/")

g.bind("ex", EX)

def sanitize(text):
    """
    Convert names into valid RDF identifiers.
    Example:
    'Inter Miami' -> 'InterMiami'
    """
    return (
        str(text)
        .replace(" ", "")
        .replace("-", "")
        .replace(".", "")
        .replace(",", "")
    )

for _, row in df.iterrows():

    player = EX[sanitize(row["playerLabel"])]
    club = EX[sanitize(row["teamLabel"])]
    nationality = EX[sanitize(row["playerCountryLabel"])]
    club_country = EX[sanitize(row["clubCountryLabel"])]

    g.add((player, RDF.type, EX.Player))
    g.add((club, RDF.type, EX.Club))
    g.add((nationality, RDF.type, EX.Country))
    g.add((club_country, RDF.type, EX.Country))

    g.add((player, EX.playsFor, club))
    g.add((player, EX.nationality, nationality))
    g.add((club, EX.locatedIn, club_country))

g.serialize(destination="football_kg_1000.ttl", format="turtle")

print("KG written to football_kg.ttl")