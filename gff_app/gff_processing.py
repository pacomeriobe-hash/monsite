# gff_processing.py
import base64
import io
import os
import uuid
import datetime
import matplotlib
import pandas as pd
from datetime import datetime
from urllib.parse import quote


matplotlib.use("Agg")
import matplotlib.pyplot as plt

def make_links(locus):
    """
    Crée plusieurs liens cliquables pour chaque locus_tag.
    """
    if not isinstance(locus, str) or locus.strip() == "":
        return ""

    loc = quote(locus)

    links = [
        f'<a class="featlink" href="https://www.ncbi.nlm.nih.gov/gene/?term={loc}" target="_blank">NCBI</a>',
        f'<a class="featlink" href="https://www.uniprot.org/uniprotkb?query={loc}" target="_blank">UniProt</a>',
        f'<a class="featlink" href="https://www.ensembl.org/Multi/Search/Results?q={loc}" target="_blank">Ensembl</a>'
    ]
    return " | ".join(links)

def process_gff(gff_file_path, tracks=None, fasta_file=None, circos=True):
    

    # --- Ouverture robuste du fichier GFF ---

    import os
    import gffutils

    if not os.path.exists(gff_file_path):
        raise FileNotFoundError(f"Le fichier {gff_file_path} est introuvable.")

    db = gffutils.create_db(
        gff_file_path,
        dbfn=":memory:",
        force=True,
        keep_order=True,
        merge_strategy="create_unique",
        sort_attribute_values=True)


    # --- Extraction des features ---
    features = []
    for feature in db.all_features():
        attr = {k: ",".join(v) for k, v in feature.attributes.items()}
        attr["type"] = feature.featuretype
        attr["start"] = feature.start
        attr["end"] = feature.end
        attr["strand"] = feature.strand
        attr["seqid"] = feature.seqid
        features.append(attr)

    df = pd.DataFrame(features)

    # --- Calcul de statistiques globales ---
    stats = df.groupby("type").agg(
        nombre=("type", "count"),
        longueur_moyenne=("end", lambda x: (x - df.loc[x.index, "start"]).mean())
    ).reset_index()

    # --- Génération du diagramme circulaire ---
    counts = stats.set_index("type")["nombre"].to_dict()


    # --- Conversion du tableau principal en HTML ---

    # Ajout des liens NCBI si locus_tag présent
    if "locus_tag" in df.columns:
        df["Links"] = df["locus_tag"].apply(make_links)


    df_html = df.to_html(classes="table table-striped table-sm", index=False, escape=False)
    stats_html = stats.to_html(classes="table table-bordered table-sm", index=False, escape=False)


    df_html = df.to_html(classes="table table-striped table-sm", index=False, escape=False)
    stats_html = stats.to_html(classes="table table-bordered table-sm", index=False, escape=False)

    # --- Date et métadonnées ---
    date_gen = datetime.now().strftime("%d/%m/%Y %H:%M")

    return {
        "summary_html": stats_html,
        "counts": counts,
        "table_html": df_html,
        "file_name": gff_file_path}
