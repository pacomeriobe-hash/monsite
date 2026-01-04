# views.py

import os
from django.conf import settings
from django.shortcuts import render
from .gff_processing import process_gff
import json


def upload_gff(request):
    if request.method == "POST":

        # Vérification de l'upload
        if "gff_file" not in request.FILES:
            return render(request, "gff_app/result.html",
                          {"error": "Aucun fichier GFF n'a été envoyé."})

        uploaded = request.FILES["gff_file"]

        # Enregistre le fichier dans /media/
        save_path = os.path.join(settings.MEDIA_ROOT, uploaded.name)
        with open(save_path, "wb+") as dest:
            for chunk in uploaded.chunks():
                dest.write(chunk)

        # Exécution du traitement
        try:
            data = process_gff(save_path, settings.MEDIA_ROOT)
        except Exception as e:
            return render(request, "gff_app/result.html",
                          {"error": f"Erreur lors du traitement du GFF : {e}"})

        # 🔥 AJOUT POUR GRAPHIQUE INTERACTIF (Plotly)
        # ---------------------------------------------------------

        if "counts" in data:  # si process_gff retourne bien un dict counts
            plot_data = {
                "labels": list(data["counts"].keys()),
                "values": list(data["counts"].values())
            }
            data["plot_json"] = json.dumps(plot_data)
        else:
            data["plot_json"] = "{}"
        # ---------------------------------------------------------

        return render(request, "gff_app/result.html", data)


    return render(request, "gff_app/upload.html")
