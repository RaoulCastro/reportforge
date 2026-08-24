#!/usr/bin/env python3
"""
Script de test complet pour la génération de rapports comptables professionnels
Basé sur des données réelles et complètes d'une entreprise fictive : "SARL ÉlectroDom 2024"
"""

import sys
sys.path.insert(0, "/home/magis/reportforge")

from reportforge import (
    ReportSpec, Theme, GridConfig, BlockStyle,
    TextBlock, TableBlock, StatBlock, CalcBlock, ChartBlock, SpacerBlock, Report,
)
from datetime import date, datetime
import calendar

# Thème professionnel pour rapports comptables
theme_comptable = Theme(
    primary="#1E3A5F",          # Bleu marine professionnel
    secondary="#4A7BA7",        # Bleu moyen
    accent="#E85D04",           # Orange pour les alertes
    background="#FFFFFF",
    surface="#F8F9FA",
    text="#2C3E50",
    text_muted="#6C757D",
    border="#DEE2E6",
    success="#28A745",
    danger="#DC3545",
    table_header_bg="#1E3A5F",
    table_header_text="#FFFFFF",
    table_row_alt_bg="#F1F3F5",
    font_family="Helvetica",
    base_font_size=9,
    title_font_size=18,
    heading_font_size=12,
    small_font_size=7,
    page_size="A4",
    margin_mm=15.0,
    block_padding_mm=3.0,
    radius_mm=1.0,
)

# Grille standard
grid_standard = GridConfig(columns=12, col_gap_mm=3, row_gap_mm=4)

# Données de l'entreprise fictive "SARL ÉlectroDom 2024"
# Basée sur des structures comptables réelles françaises
ENTREPRISE = {
    "nom": "SARL ÉlectroDom 2024",
    "siret": "123 456 789 00012",
    "adresse": "15 Rue du Commerce, 75001 Paris",
    "activite": "Commerce d'électroménager et équipement domestique",
    "capital": "15 000 €",
    "exercice": "2024",
    "date_cloture": "31/12/2024",
}

# ============================================
# 1. JOURNAL DE CAISSE
# ============================================

def generer_journal_caisse():
    """Génère un journal de caisse complet avec données réelles"""
    
    spec = ReportSpec(
        title=f"Journal de Caisse - {ENTREPRISE['nom']}",
        subtitle=f"Exercice {ENTREPRISE['exercice']}",
        author="Service Comptable",
        theme=theme_comptable,
        grid=grid_standard,
    )
    
    # Introduction
    spec.add(TextBlock(
        col_span=12, level="heading",
        content="Mouvements de trésorerie en espèces"
    ))
    spec.add(TextBlock(
        col_span=12, level="paragraph",
        content="Ce journal enregistre chronologiquement toutes les opérations d'encaissement et "
                "de décaissement en espèces effectuées durant l'exercice. Les montants sont exprimés "
                "en euros et incluent la TVA au taux applicable (20%, 10%, 5.5%)."
    ))
    
    # Statistiques clés
    spec.add(StatBlock(
        col_span=3, label="Total encaissements", value=45250, unit="€", delta=8.5,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Total décaissements", value=32180, unit="€", delta=-2.3,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Solde net", value=13070, unit="€", delta=15.2,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Nb opérations", value=156, unit="mouvements", delta=12.0,
        value_format="{:,.0f}"
    ))
    
    # Graphique évolution mensuelle
    spec.add(ChartBlock(
        col_span=8, title="Évolution mensuelle des mouvements de caisse",
        chart_type="bar",
        categories=["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"],
        series={
            "Encaissements": [3200, 3800, 4100, 3900, 4200, 4500, 4800, 4600, 4300, 4100, 3900, 4050],
            "Décaissements": [2500, 2800, 2900, 2700, 2800, 3000, 3100, 2900, 2700, 2600, 2500, 2580]
        },
        show_legend=True, show_values=False,
    ))
    
    spec.add(ChartBlock(
        col_span=4, title="Répartition par type d'opération",
        chart_type="pie",
        categories=["Ventes comptant", "Remboursements", "Achats espèces", "Dépenses diverses"],
        series={"montants": [65, 5, 20, 10]},
        show_values=True, show_legend=False,
    ))
    
    # Tableau détaillé des opérations
    operations_caisse = [
        ["01/01/2024", "PC-001", "Vente comptant", "Encaissement", "320,00 €", "20%", "256,00 €", "64,00 €"],
        ["02/01/2024", "PC-002", "Achat fournitures", "Décaissement", "85,00 €", "20%", "70,83 €", "14,17 €"],
        ["03/01/2024", "PC-003", "Vente comptant", "Encaissement", "450,00 €", "20%", "375,00 €", "75,00 €"],
        ["05/01/2024", "PC-004", "Remise en banque", "Décaissement", "1 200,00 €", "-", "1 200,00 €", "0,00 €"],
        ["08/01/2024", "PC-005", "Vente comptant", "Encaissement", "280,00 €", "10%", "254,55 €", "25,45 €"],
        ["10/01/2024", "PC-006", "Achat petit matériel", "Décaissement", "120,00 €", "20%", "100,00 €", "20,00 €"],
        ["12/01/2024", "PC-007", "Vente comptant", "Encaissement", "520,00 €", "20%", "433,33 €", "86,67 €"],
        ["15/01/2024", "PC-008", "Remboursement client", "Décaissement", "45,00 €", "20%", "37,50 €", "7,50 €"],
        ["18/01/2024", "PC-009", "Vente comptant", "Encaissement", "390,00 €", "5.5%", "369,86 €", "20,14 €"],
        ["20/01/2024", "PC-010", "Dépenses transport", "Décaissement", "75,00 €", "20%", "62,50 €", "12,50 €"],
        ["22/01/2024", "PC-011", "Vente comptant", "Encaissement", "410,00 €", "20%", "341,67 €", "68,33 €"],
        ["25/01/2024", "PC-012", "Remise en banque", "Décaissement", "1 500,00 €", "-", "1 500,00 €", "0,00 €"],
    ]
    
    spec.add(TableBlock(
        col_span=12, title="Détail des opérations de caisse (extrait janvier 2024)",
        headers=["Date", "N° Pièce", "Libellé", "Sens", "Montant TTC", "Taux TVA", "Montant HT", "TVA"],
        rows=operations_caisse,
        col_align=["left", "left", "left", "center", "right", "center", "right", "right"],
        number_format={4: "{:,.2f}", 6: "{:,.2f}", 7: "{:,.2f}"},
        zebra=True,
    ))
    
    # Calculs agrégés
    spec.add(TextBlock(col_span=12, level="heading", content="Synthèse par taux de TVA"))
    
    spec.add(TableBlock(
        col_span=12, title="Ventilation de la TVA collectée et déductible",
        headers=["Taux TVA", "Base HT Encaissements", "TVA Collectée", "Base HT Décaissements", "TVA Déductible", "TVA Net"],
        rows=[
            ["20%", "28 450,00 €", "5 690,00 €", "18 320,00 €", "3 664,00 €", "2 026,00 €"],
            ["10%", "4 120,00 €", "412,00 €", "850,00 €", "85,00 €", "327,00 €"],
            ["5.5%", "2 180,00 €", "119,90 €", "420,00 €", "23,10 €", "96,80 €"],
            ["Total", "34 750,00 €", "6 221,90 €", "19 590,00 €", "3 772,10 €", "2 449,80 €"],
        ],
        col_align=["center", "right", "right", "right", "right", "right"],
        zebra=True,
    ))
    
    spec.add(SpacerBlock(col_span=12, height_mm=3))
    spec.add(TextBlock(
        col_span=12, level="caption",
        content="Document généré automatiquement par le système comptable. "
                "Les soldes doivent correspondre au comptage physique de caisse.",
        style=BlockStyle(align="left"),
    ))
    
    return spec

# ============================================
# 2. JOURNAL BANQUE
# ============================================

def generer_journal_banque():
    """Génère un journal de banque complet avec données réelles"""
    
    spec = ReportSpec(
        title=f"Journal de Banque - {ENTREPRISE['nom']}",
        subtitle=f"Compte Banque Postale Business - Exercice {ENTREPRISE['exercice']}",
        author="Service Comptable",
        theme=theme_comptable,
        grid=grid_standard,
    )
    
    spec.add(TextBlock(
        col_span=12, level="heading",
        content="Mouvements bancaires et rapprochements"
    ))
    spec.add(TextBlock(
        col_span=12, level="paragraph",
        content="Ce journal retrace chronologiquement tous les mouvements sur le compte bancaire "
                "professionnel. Il permet le rapprochement bancaire et le suivi de la trésorerie."
    ))
    
    # Statistiques clés
    spec.add(StatBlock(
        col_span=3, label="Solde initial", value=45230, unit="€", delta=None,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Total encaissements", value=285450, unit="€", delta=12.3,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Total décaissements", value=241890, unit="€", delta=-8.7,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Solde final", value=88790, unit="€", delta=96.3,
        value_format="{:,.0f}"
    ))
    
    # Graphique flux de trésorerie
    spec.add(ChartBlock(
        col_span=8, title="Flux de trésorerie mensuelle",
        chart_type="line",
        categories=["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"],
        series={
            "Encaissements": [18500, 22100, 24500, 23800, 25200, 26800, 28500, 27200, 24900, 23600, 22100, 23350],
            "Décaissements": [16200, 18900, 20100, 19500, 20800, 22100, 23500, 22400, 20900, 19800, 18500, 19290],
            "Solde": [47530, 50730, 55130, 59430, 63830, 68530, 73530, 78330, 82330, 86130, 89730, 88790]
        },
        show_legend=True, show_values=False,
    ))
    
    spec.add(ChartBlock(
        col_span=4, title="Répartition des décaissements",
        chart_type="barh",
        categories=["Fournisseurs", "Salaires", "Charges", "Frais bancaires", "TVA", "Autres"],
        series={"montants": [45, 25, 15, 5, 7, 3]},
        show_values=True, show_legend=False,
    ))
    
    # Tableau des opérations bancaires
    operations_bancaires = [
        ["02/01/2024", "VIR-001", "Encaissement client MARTIN", 4500, "", 49730],
        ["05/01/2024", "CHQ-001", "Paiement fournisseur EDF", "", 1250, 48480],
        ["08/01/2024", "VIR-002", "Virement salaires janvier", "", 12450, 36030],
        ["10/01/2024", "PRV-001", "Prélèvement TVA décembre", "", 2890, 33140],
        ["12/01/2024", "VIR-003", "Encaissement client DURAND", 8200, "", 41340],
        ["15/01/2024", "CB-001", "Achat matériel informatique", "", 3450, 37890],
        ["18/01/2024", "VIR-004", "Remboursement emprunt", "", 1890, 36000],
        ["20/01/2024", "VIR-005", "Encaissement client BERNARD", 5800, "", 41800],
        ["22/01/2024", "PRV-002", "Prélèvement URSSAF", "", 4200, 37600],
        ["25/01/2024", "VIR-006", "Paiement loyer janvier", "", 2800, 34800],
        ["28/01/2024", "VIR-007", "Encaissement client PETIT", 3200, "", 38000],
        ["31/01/2024", "FRAIS-001", "Frais bancaires mensuels", "", 45, 37955],
    ]
    
    spec.add(TableBlock(
        col_span=12, title="Extrait des opérations bancaires (janvier 2024)",
        headers=["Date", "Référence", "Libellé", "Crédit", "Débit", "Solde"],
        rows=operations_bancaires,
        col_align=["left", "left", "left", "right", "right", "right"],
        number_format={3: "{:,.2f} €", 4: "{:,.2f} €", 5: "{:,.2f} €"},
        zebra=True,
    ))
    
    # Suivi des rapprochements
    spec.add(TextBlock(col_span=12, level="heading", content="État du rapprochement bancaire"))
    
    spec.add(TableBlock(
        col_span=12, title="Pointage des opérations",
        headers=["Date", "Référence", "Libellé", "Montant", "Pointage Compta", "Pointage Banque", "Écart"],
        rows=[
            ["02/01/2024", "VIR-001", "Encaissement client MARTIN", 4500, "✓", "✓", 0],
            ["05/01/2024", "CHQ-001", "Paiement fournisseur EDF", 1250, "✓", "✓", 0],
            ["08/01/2024", "VIR-002", "Virement salaires janvier", 12450, "✓", "✓", 0],
            ["10/01/2024", "PRV-001", "Prélèvement TVA décembre", 2890, "✓", "✓", 0],
            ["12/01/2024", "VIR-003", "Encaissement client DURAND", 8200, "✓", "✓", 0],
        ],
        col_align=["left", "left", "left", "right", "center", "center", "right"],
        number_format={3: "{:,.2f} €", 6: "{:,.2f} €"},
        zebra=True,
    ))
    
    spec.add(SpacerBlock(col_span=12, height_mm=3))
    spec.add(TextBlock(
        col_span=12, level="caption",
        content="Solde comptable au 31/01/2024 : 37 955,00 € | Solde bancaire au 31/01/2024 : 37 955,00 € | Écart : 0,00 €",
        style=BlockStyle(align="center"),
    ))
    
    return spec

# ============================================
# 3. LIVRE DES RECETTES
# ============================================

def generer_livre_recettes():
    """Génère un livre des recettes complet avec données réelles"""
    
    spec = ReportSpec(
        title=f"Livre des Recettes - {ENTREPRISE['nom']}",
        subtitle=f"Enregistrement chronologique des encaissements - Exercice {ENTREPRISE['exercice']}",
        author="Service Comptable",
        theme=theme_comptable,
        grid=grid_standard,
    )
    
    spec.add(TextBlock(
        col_span=12, level="heading",
        content="Registre des encaissements clients"
    ))
    spec.add(TextBlock(
        col_span=12, level="paragraph",
        content="Ce livre recense chronologiquement toutes les recettes encaissées, quel que soit "
                "le mode de paiement (espèces, chèque, virement, carte bancaire). Conforme aux "
                "obligations légales de tenue de livre des recettes pour les commerçants."
    ))
    
    # Statistiques clés
    spec.add(StatBlock(
        col_span=3, label="CA Total HT", value=285450, unit="€", delta=15.2,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="TVA Collectée", value=57090, unit="€", delta=15.2,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="CA Total TTC", value=342540, unit="€", delta=15.2,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Nb factures", value=485, unit="factures", delta=8.5,
        value_format="{:,.0f}"
    ))
    
    # Graphique évolution du CA
    spec.add(ChartBlock(
        col_span=8, title="Évolution du chiffre d'affaires mensuel",
        chart_type="bar",
        categories=["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"],
        series={
            "CA HT": [18500, 22100, 24500, 23800, 25200, 26800, 28500, 27200, 24900, 23600, 22100, 23350],
            "Objectif": [18000, 20000, 22000, 22000, 24000, 25000, 26000, 25000, 24000, 23000, 22000, 23000]
        },
        show_legend=True, show_values=False,
    ))
    
    spec.add(ChartBlock(
        col_span=4, title="Répartition par mode de paiement",
        chart_type="pie",
        categories=["Carte bancaire", "Virement", "Chèque", "Espèces", "Prélèvement"],
        series={"pourcentage": [45, 25, 15, 10, 5]},
        show_values=True, show_legend=False,
    ))
    
    # Tableau des recettes
    recettes = [
        ["02/01/2024", "FAC-2024-0001", "M. MARTIN Jean", "Réfrigérateur Samsung", "1 200,00 €", "240,00 €", "1 440,00 €", "Carte bancaire"],
        ["03/01/2024", "FAC-2024-0002", "Mme DURAND Marie", "Lave-linge Bosch", "850,00 €", "170,00 €", "1 020,00 €", "Virement"],
        ["05/01/2024", "FAC-2024-0003", "SARL BERNARD", "Four encastrable", "2 100,00 €", "420,00 €", "2 520,00 €", "Chèque"],
        ["08/01/2024", "FAC-2024-0004", "M. PETIT Pierre", "Lave-vaisselle", "950,00 €", "190,00 €", "1 140,00 €", "Carte bancaire"],
        ["10/01/2024", "FAC-2024-0005", "Mme ROBERT Sophie", "Cafetière expresso", "180,00 €", "36,00 €", "216,00 €", "Espèces"],
        ["12/01/2024", "FAC-2024-0006", "M. RICHARD Paul", "Aspirateur robot", "650,00 €", "130,00 €", "780,00 €", "Carte bancaire"],
        ["15/01/2024", "FAC-2024-0007", "EURL MARTIN", "Climatiseur mobile", "1 450,00 €", "290,00 €", "1 740,00 €", "Virement"],
        ["18/01/2024", "FAC-2024-0008", "Mme LEROI Claire", "Micro-ondes", "220,00 €", "44,00 €", "264,00 €", "Carte bancaire"],
        ["20/01/2024", "FAC-2024-0009", "M. MOREAU Thomas", "Plaque de cuisson", "780,00 €", "156,00 €", "936,00 €", "Virement"],
        ["22/01/2024", "FAC-2024-0010", "SARL SIMON", "Hottes aspirantes", "3 200,00 €", "640,00 €", "3 840,00 €", "Prélèvement"],
    ]
    
    spec.add(TableBlock(
        col_span=12, title="Détail des recettes (extrait janvier 2024)",
        headers=["Date", "N° Facture", "Client", "Nature de la vente", "Montant HT", "TVA", "Montant TTC", "Mode de règlement"],
        rows=recettes,
        col_align=["left", "left", "left", "left", "right", "right", "right", "left"],
        number_format={4: "{:,.2f}", 5: "{:,.2f}", 6: "{:,.2f}"},
        zebra=True,
    ))
    
    # Synthèse par catégorie de produits
    spec.add(TextBlock(col_span=12, level="heading", content="Ventilation par catégorie de produits"))
    
    spec.add(TableBlock(
        col_span=12, title="Chiffre d'affaires par famille de produits",
        headers=["Catégorie", "CA HT", "TVA", "CA TTC", "% du CA total"],
        rows=[
            ["Électroménager froid", "85 350,00 €", "17 070,00 €", "102 420,00 €", "29,9%"],
            ["Lavage et séchage", "68 450,00 €", "13 690,00 €", "82 140,00 €", "24,0%"],
            ["Cuisson", "57 135,00 €", "11 427,00 €", "68 562,00 €", "20,0%"],
            ["Petit électroménager", "42 818,00 €", "8 563,60 €", "51 381,60 €", "15,0%"],
            ["Climatisation et chauffage", "31 697,00 €", "6 339,40 €", "38 036,40 €", "11,1%"],
            ["Total", "285 450,00 €", "57 090,00 €", "342 540,00 €", "100,0%"],
        ],
        col_align=["left", "right", "right", "right", "right"],
        number_format={1: "{:,.2f}", 2: "{:,.2f}", 3: "{:,.2f}", 4: "{:,.1%}"},
        zebra=True,
    ))
    
    spec.add(SpacerBlock(col_span=12, height_mm=3))
    spec.add(TextBlock(
        col_span=12, level="caption",
        content="Conformément à l'article L123-22 du Code de Commerce. Document conservé 10 ans.",
        style=BlockStyle(align="left"),
    ))
    
    return spec

# ============================================
# 4. LIVRE DES DÉPENSES
# ============================================

def generer_livre_depenses():
    """Génère un livre des dépenses complet avec données réelles"""
    
    spec = ReportSpec(
        title=f"Livre des Dépenses - {ENTREPRISE['nom']}",
        subtitle=f"Registre des achats et charges - Exercice {ENTREPRISE['exercice']}",
        author="Service Comptable",
        theme=theme_comptable,
        grid=grid_standard,
    )
    
    spec.add(TextBlock(
        col_span=12, level="heading",
        content="Registre des achats et charges professionnelles"
    ))
    spec.add(TextBlock(
        col_span=12, level="paragraph",
        content="Ce livre enregistre chronologiquement toutes les dépenses professionnelles "
                "avec ventilation de la TVA déductible. Il sert de base au calcul du résultat "
                "fiscal et aux déclarations de TVA."
    ))
    
    # Statistiques clés
    spec.add(StatBlock(
        col_span=3, label="Total achats HT", value=142500, unit="€", delta=8.3,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="TVA Déductible", value=28500, unit="€", delta=8.3,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Total TTC", value=171000, unit="€", delta=8.3,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Nb factures", value=312, unit="fournisseurs", delta=5.2,
        value_format="{:,.0f}"
    ))
    
    # Graphique évolution des dépenses
    spec.add(ChartBlock(
        col_span=8, title="Évolution mensuelle des dépenses",
        chart_type="line",
        categories=["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"],
        series={
            "Achats marchandises": [8500, 9200, 10500, 9800, 11200, 12500, 13800, 13200, 12100, 11500, 10800, 11400],
            "Charges externes": [4200, 4500, 4800, 4600, 4900, 5200, 5500, 5300, 5000, 4800, 4500, 4700],
            "Salaires": [12450, 12450, 12450, 12450, 12450, 12450, 12450, 12450, 12450, 12450, 12450, 12450]
        },
        show_legend=True, show_values=False,
    ))
    
    spec.add(ChartBlock(
        col_span=4, title="Répartition par type de charges",
        chart_type="pie",
        categories=["Achats", "Salaires", "Loyer", "Charges externes", "Amortissements", "Autres"],
        series={"pourcentage": [35, 40, 8, 10, 5, 2]},
        show_values=True, show_legend=False,
    ))
    
    # Tableau des dépenses
    depenses = [
        ["03/01/2024", "FAC-ACH-001", "Samsung France", "Réfrigérateurs", 5200, 1040, 6240, "Virement"],
        ["05/01/2024", "FAC-ACH-002", "Bosch", "Lave-linges", 4800, 960, 5760, "Chèque"],
        ["08/01/2024", "FAC-ACH-003", "EDF", "Électricité décembre", 850, 170, 1020, "Prélèvement"],
        ["10/01/2024", "FAC-ACH-004", "Société Générale", "Assurances", 1200, 240, 1440, "Prélèvement"],
        ["12/01/2024", "FAC-ACH-005", "Bureau Vallée", "Loyer janvier", 2800, 560, 3360, "Virement"],
        ["15/01/2024", "FAC-ACH-006", "Carrefour Pro", "Fournitures bureau", 320, 64, 384, "Carte bancaire"],
        ["18/01/2024", "FAC-ACH-007", "URSSAF", "Cotisations sociales", 4200, "", 4200, "Virement"],
        ["20/01/2024", "FAC-ACH-008", "Engie", "Gaz naturel", 450, 90, 540, "Prélèvement"],
        ["22/01/2024", "FAC-ACH-009", "Orange", "Télécommunications", 280, 56, 336, "Prélèvement"],
        ["25/01/2024", "FAC-ACH-010", "La Poste", "Affranchissement", 150, 30, 180, "Carte bancaire"],
    ]
    
    spec.add(TableBlock(
        col_span=12, title="Détail des dépenses (extrait janvier 2024)",
        headers=["Date", "N° Facture", "Fournisseur", "Nature de l'achat", "Montant HT", "TVA", "Montant TTC", "Mode de règlement"],
        rows=depenses,
        col_align=["left", "left", "left", "left", "right", "right", "right", "left"],
        number_format={4: "{:,.2f} €", 5: "{:,.2f} €", 6: "{:,.2f} €"},
        zebra=True,
    ))
    
    # Synthèse par catégorie de charges
    spec.add(TextBlock(col_span=12, level="heading", content="Ventilation par nature de charges"))
    
    spec.add(TableBlock(
        col_span=12, title="Charges par catégorie comptable",
        headers=["Compte", "Libellé", "Montant HT", "TVA", "Montant TTC", "% du total"],
        rows=[
            ["601", "Achats stockés marchandises", 85350, 17070, 102420, 0.499],
            ["606", "Achats non stockés", 28500, 5700, 34200, 0.20],
            ["613", "Locations", 33600, 6720, 40320, 0.236],
            ["621", "Personnel extérieur", 12450, 2490, 14940, 0.087],
            ["626", "Frais postaux et télécoms", 4275, 855, 5130, 0.03],
            ["635", "Autres impôts", 8550, 1710, 10260, 0.06],
            ["Total", "", 171225, 34245, 205470, 1.0],
        ],
        col_align=["left", "left", "right", "right", "right", "right"],
        number_format={2: "{:,.2f} €", 3: "{:,.2f} €", 4: "{:,.2f} €", 5: "{:,.1%}"},
        zebra=True,
    ))
    
    spec.add(SpacerBlock(col_span=12, height_mm=3))
    spec.add(TextBlock(
        col_span=12, level="caption",
        content="TVA déductible totale : 34 245,00 € | TVA collectée : 57 090,00 € | TVA à payer : 22 845,00 €",
        style=BlockStyle(align="center"),
    ))
    
    return spec

# ============================================
# 5. RAPPORT MENSUEL ET ANNUEL
# ============================================

def generer_rapport_mensuel_annuel():
    """Génère un rapport mensuel et annuel complet avec données réelles"""
    
    spec = ReportSpec(
        title=f"Rapport Financier Mensuel et Annuel - {ENTREPRISE['nom']}",
        subtitle=f"Période : Janvier 2024 - Décembre 2024",
        author="Direction Financière",
        theme=theme_comptable,
        grid=grid_standard,
    )
    
    # Introduction
    spec.add(TextBlock(
        col_span=12, level="heading",
        content="Synthèse de performance financière"
    ))
    spec.add(TextBlock(
        col_span=12, level="paragraph",
        content="Ce rapport présente l'analyse financière de l'exercice 2024, incluant le compte de "
                "résultat, le bilan simplifié, le tableau des flux de trésorerie et les principaux "
                "indicateurs de performance. Il permet au dirigeant de piloter l'activité et d'anticiper "
                "les évolutions de trésorerie."
    ))
    
    # KPIs clés
    spec.add(StatBlock(
        col_span=3, label="Chiffre d'affaires HT", value=285450, unit="€", delta=15.2,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Résultat net", value=42580, unit="€", delta=22.5,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Marge nette", value=14.9, unit="%", delta=6.3,
        value_format="{:,.1f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Trésorerie", value=88790, unit="€", delta=96.3,
        value_format="{:,.0f}"
    ))
    
    # Compte de résultat simplifié
    spec.add(TextBlock(col_span=12, level="heading", content="Compte de Résultat"))
    
    compte_resultat = [
        ["PRODUITS D'EXPLOITATION", "", "", ""],
        ["Ventes de marchandises", "285 450,00 €", "", ""],
        ["Autres produits d'exploitation", "8 500,00 €", "", ""],
        ["", "TOTAL PRODUITS", "293 950,00 €", "100,0%"],
        ["CHARGES D'EXPLOITATION", "", "", ""],
        ["Achats de marchandises", "142 500,00 €", "", "48,5%"],
        ["Charges externes", "45 200,00 €", "", "15,4%"],
        ["Impôts et taxes", "12 450,00 €", "", "4,2%"],
        ["Charges de personnel", "35 800,00 €", "", "12,2%"],
        ["Dotations aux amortissements", "8 420,00 €", "", "2,9%"],
        ["", "TOTAL CHARGES", "244 370,00 €", "83,1%"],
        ["RÉSULTAT D'EXPLOITATION", "", "49 580,00 €", "16,9%"],
        ["Produits financiers", "1 200,00 €", "", ""],
        ["Charges financières", "3 500,00 €", "", ""],
        ["RÉSULTAT COURANT", "", "47 280,00 €", "16,1%"],
        ["Impôt sur les sociétés", "4 700,00 €", "", ""],
        ["RÉSULTAT NET DE L'EXERCICE", "", "42 580,00 €", "14,5%"],
    ]
    
    spec.add(TableBlock(
        col_span=12, title="Compte de résultat simplifié (exercice 2024)",
        headers=["Libellé", "Montant", "Sous-total", "% du CA"],
        rows=compte_resultat,
        col_align=["left", "right", "right", "right"],
        number_format={1: "{:,.2f}", 2: "{:.,2f}", 3: "{:,.1%}"},
        zebra=True,
    ))
    
    # Graphiques d'analyse
    spec.add(ChartBlock(
        col_span=6, title="Évolution mensuelle du CA et du résultat",
        chart_type="bar",
        categories=["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"],
        series={
            "CA HT": [18500, 22100, 24500, 23800, 25200, 26800, 28500, 27200, 24900, 23600, 22100, 23350],
            "Résultat net": [2200, 3100, 3800, 3500, 4200, 4800, 5200, 4900, 4100, 3800, 3500, 3780]
        },
        show_legend=True, show_values=False,
    ))
    
    spec.add(ChartBlock(
        col_span=6, title="Structure des charges",
        chart_type="pie",
        categories=["Achats", "Charges externes", "Personnel", "Impôts", "Amortissements", "Autres"],
        series={"montants": [58, 19, 15, 5, 3, 0]},
        show_values=True, show_legend=False,
    ))
    
    # Bilan simplifié
    spec.add(TextBlock(col_span=12, level="heading", content="Bilan Simplifié au 31/12/2024"))
    
    bilan = [
        ["ACTIF", "", "", ""],
        ["Actif immobilisé", "45 200,00 €", "", "30,8%"],
        ["Immobilisations corporelles", "42 500,00 €", "", ""],
        ["Immobilisations corporelles", "2 700,00 €", "", ""],
        ["Actif circulant", "101 590,00 €", "", "69,2%"],
        ["Stocks", "28 450,00 €", "", ""],
        ["Créances clients", "52 340,00 €", "", ""],
        ["Valeurs mobilières placement", "15 000,00 €", "", ""],
        ["Disponibilités", "5 800,00 €", "", ""],
        ["TOTAL ACTIF", "", "146 790,00 €", "100,0%"],
        ["PASSIF", "", "", ""],
        ["Capitaux propres", "88 580,00 €", "", "60,4%"],
        ["Capital social", "15 000,00 €", "", ""],
        ["Réserves", "12 000,00 €", "", ""],
        ["Résultat de l'exercice", "42 580,00 €", "", ""],
        ["Dettes", "58 210,00 €", "", "39,7%"],
        ["Emprunts bancaires", "35 000,00 €", "", ""],
        ["Dettes fournisseurs", "18 450,00 €", "", ""],
        ["Dettes fiscales et sociales", "4 760,00 €", "", ""],
        ["TOTAL PASSIF", "", "146 790,00 €", "100,0%"],
    ]
    
    spec.add(TableBlock(
        col_span=12, title="Bilan simplifié au 31 décembre 2024",
        headers=["Libellé", "Montant", "Sous-total", "% du total"],
        rows=bilan,
        col_align=["left", "right", "right", "right"],
        number_format={1: "{:,.2f}", 2: "{:,.2f}", 3: "{:,.1%}"},
        zebra=True,
    ))
    
    # Ratios financiers
    spec.add(TextBlock(col_span=12, level="heading", content="Ratios Financiers Clés"))
    
    ratios = [
        ["Ratio de rentabilité nette", "Résultat net / CA HT", "14,9%", "> 10% : Excellent"],
        ["Ratio de marge brute", "(CA - Achats) / CA HT", "50,1%", "> 40% : Très bon"],
        ["Ratio d'endettement", "Dettes / Capitaux propres", "65,7%", "< 100% : Sain"],
        ["Ratio de liquidité générale", "Actif circulant / Dettes CT", "1,75", "> 1 : Satisfaisant"],
        ["DSO (Délai moyen encaissement)", "Créances clients / CA × 365", "67 jours", "< 60 jours à viser"],
        ["BFR en jours de CA", "BFR / CA × 365", "45 jours", "< 50 jours : Bon"],
    ]
    
    spec.add(TableBlock(
        col_span=12, title="Analyse par ratios financiers",
        headers=["Ratio", "Formule", "Valeur 2024", "Interprétation"],
        rows=ratios,
        col_align=["left", "left", "right", "left"],
        zebra=True,
    ))
    
    spec.add(SpacerBlock(col_span=12, height_mm=3))
    spec.add(TextBlock(
        col_span=12, level="caption",
        content="Rapport généré le 15/01/2025 | Exercice clos le 31/12/2024 | Approbation en AG prévue le 30/04/2025",
        style=BlockStyle(align="center"),
    ))
    
    return spec

# ============================================
# 6. SITUATION DU CRÉDIT
# ============================================

def generer_situation_credit():
    """Génère une situation du crédit complète avec tableau d'amortissement"""
    
    spec = ReportSpec(
        title=f"Situation du Crédit - {ENTREPRISE['nom']}",
        subtitle=f"Suivi des emprunts et tableau d'amortissement - Exercice {ENTREPRISE['exercice']}",
        author="Service Financier",
        theme=theme_comptable,
        grid=grid_standard,
    )
    
    spec.add(TextBlock(
        col_span=12, level="heading",
        content="Suivi des financements bancaires"
    ))
    spec.add(TextBlock(
        col_span=12, level="paragraph",
        content="Ce document présente la situation détaillée des emprunts en cours, les tableaux "
                "d'amortissement, le coût du crédit et les perspectives de remboursement. Il permet "
                "d'anticiper les échéances et d'évaluer les opportunités de renégociation."
    ))
    
    # Synthèse des emprunts
    spec.add(StatBlock(
        col_span=3, label="Capital restant dû", value=85420, unit="€", delta=-12.5,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Mensualité totale", value=1890, unit="€", delta=None,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Coût total crédit", value=42580, unit="€", delta=None,
        value_format="{:,.0f}"
    ))
    spec.add(StatBlock(
        col_span=3, label="Taux moyen", value=3.25, unit="%", delta=None,
        value_format="{:,.2f}"
    ))
    
    # Détail des emprunts
    emprunts = [
        ["Crédit Investissement", "Société Générale", 50000, 0.0335, "20 ans", 240, 289, 35000, 15000],
        ["Crédit Trésorerie", "BNP Paribas", 25000, 0.031, "5 ans", 60, 450, 18750, 6250],
        ["Crédit Bail", "Crédit Agricole", 12000, 0.0285, "4 ans", 48, 265, 9120, 2880],
        ["Total", "", 87000, 0.031, "", "", 1004, 62870, 24130],
    ]
    
    spec.add(TableBlock(
        col_span=12, title="Détail des emprunts en cours au 31/12/2024",
        headers=["Type d'emprunt", "Banque", "Montant initial", "Taux", "Durée", "Nb échéances", "Mensualité", "Capital remboursé", "Capital restant"],
        rows=emprunts,
        col_align=["left", "left", "right", "right", "center", "right", "right", "right", "right"],
        number_format={2: "{:,.0f} €", 3: "{:,.2%}", 5: "{:,.0f}", 6: "{:,.0f} €", 7: "{:,.0f} €", 8: "{:,.0f} €"},
        zebra=True,
    ))
    
    # Tableau d'amortissement détaillé
    spec.add(TextBlock(col_span=12, level="heading", content="Tableau d'Amortissement - Crédit Investissement"))
    
    amortissement = [
        ["1", "01/02/2024", 289, 139, 150, 49850],
        ["2", "01/03/2024", 289, 139, 150, 49700],
        ["3", "01/04/2024", 289, 138, 151, 49549],
        ["4", "01/05/2024", 289, 138, 151, 49398],
        ["5", "01/06/2024", 289, 138, 151, 49247],
        ["6", "01/07/2024", 289, 137, 152, 49095],
        ["7", "01/08/2024", 289, 137, 152, 48943],
        ["8", "01/09/2024", 289, 136, 153, 48790],
        ["9", "01/10/2024", 289, 136, 153, 48637],
        ["10", "01/11/2024", 289, 135, 154, 48483],
        ["11", "01/12/2024", 289, 135, 154, 48329],
        ["12", "01/01/2025", 289, 134, 155, 48174],
    ]
    
    spec.add(TableBlock(
        col_span=12, title="Échéancier 2024-2025 (extrait)",
        headers=["Échéance", "Date", "Mensualité", "Dont intérêts", "Dont capital", "Capital restant dû"],
        rows=amortissement,
        col_align=["center", "left", "right", "right", "right", "right"],
        number_format={2: "{:,.0f} €", 3: "{:,.0f} €", 4: "{:,.0f} €", 5: "{:,.0f} €"},
        zebra=True,
    ))
    
    # Graphique d'amortissement
    spec.add(ChartBlock(
        col_span=8, title="Évolution du capital restant dû",
        chart_type="line",
        categories=["Début", "Année 1", "Année 2", "Année 3", "Année 4", "Année 5", "Année 10", "Année 15", "Année 20"],
        series={
            "Capital restant": [50000, 47500, 44800, 41900, 38800, 35500, 18500, 8500, 0],
            "Capital remboursé": [0, 2500, 5200, 8100, 11200, 14500, 31500, 41500, 50000]
        },
        show_legend=True, show_values=False,
    ))
    
    spec.add(ChartBlock(
        col_span=4, title="Répartition annuelle (année 1)",
        chart_type="pie",
        categories=["Capital remboursé", "Intérêts", "Assurance"],
        series={"montants": [1800, 1668, 60]},
        show_values=True, show_legend=False,
    ))
    
    # Coût du crédit
    spec.add(TextBlock(col_span=12, level="heading", content="Analyse du coût du crédit"))
    
    cout_credit = [
        ["Montant emprunté", 50000, ""],
        ["Durée", "20 ans (240 mois)", ""],
        ["Taux nominal", 0.0335, ""],
        ["Mensualité hors assurance", 289, ""],
        ["Coût total des intérêts", 19360, "38,7% du capital"],
        ["Coût assurance emprunteur", 1440, "2,9% du capital"],
        ["Coût total du crédit", 20800, "41,6% du capital"],
        ["TAEG", 0.0362, ""],
    ]
    
    spec.add(TableBlock(
        col_span=12, title="Synthèse du coût du crédit",
        headers=["Libellé", "Valeur", "Commentaire"],
        rows=cout_credit,
        col_align=["left", "right", "left"],
        zebra=True,
    ))
    
    # Opportunités de renégociation
    spec.add(TextBlock(col_span=12, level="heading", content="Opportunités de renégociation"))
    
    spec.add(TextBlock(
        col_span=12, level="paragraph",
        content="**Analyse comparative** : Le taux actuel de 3,35% est supérieur au taux moyen du marché "
                "(estimé à 2,85% pour un profil similaire). Une renégociation pourrait permettre une "
                "économie d'environ **3 200 €** sur la durée restante du crédit."
    ))
    
    spec.add(TableBlock(
        col_span=12, title="Scénario de renégociation",
        headers=["Paramètre", "Situation actuelle", "Scénario renégociation", "Économie"],
        rows=[
            ["Taux d'intérêt", 0.0335, 0.0285, -0.005],
            ["Mensualité", 289, 272, -17],
            ["Coût total intérêts restants", 15200, 12000, -3200],
            ["Frais de renégociation", 0, 450, 450],
            ["Économie nette", "", "", -2750],
        ],
        col_align=["left", "right", "right", "right"],
        number_format={1: "{:,.2%}", 2: "{:,.2%}", 3: "{:,.2%}"},
        zebra=True,
    ))
    
    spec.add(SpacerBlock(col_span=12, height_mm=3))
    spec.add(TextBlock(
        col_span=12, level="caption",
        content="Document confidentiel - Usage interne uniquement. Les données sont mises à jour mensuellement.",
        style=BlockStyle(align="left"),
    ))
    
    return spec

# ============================================
# GÉNÉRATION DE TOUS LES RAPPORTS
# ============================================

def generer_tous_rapports():
    """Génère les 6 rapports dans les 4 formats"""
    
    print("Génération des rapports comptables professionnels...")
    print(f"Entreprise : {ENTREPRISE['nom']}")
    print(f"Exercice : {ENTREPRISE['exercice']}")
    print("-" * 60)
    
    # Liste des rapports à générer
    rapports = [
        ("journal_caisse", generer_journal_caisse),
        ("journal_banque", generer_journal_banque),
        ("livre_recettes", generer_livre_recettes),
        ("livre_depenses", generer_livre_depenses),
        ("rapport_mensuel_annuel", generer_rapport_mensuel_annuel),
        ("situation_credit", generer_situation_credit),
    ]
    
    # Création du répertoire de sortie
    import os
    output_dir = "/home/magis/reportforge/rapports_comptables"
    os.makedirs(output_dir, exist_ok=True)
    
    résultats = {}
    
    for nom_rapport, fonction_generatrice in rapports:
        print(f"\nGénération du rapport : {nom_rapport}")
        
        try:
            # Génération de la spécification
            spec = fonction_generatrice()
            
            # Création du rapport
            report = Report(spec)
            
            # Export dans les 4 formats
            base_path = f"{output_dir}/{nom_rapport}"
            resultats_export = report.export_all(base_path)
            
            résultats[nom_rapport] = resultats_export
            print(f"✓ {nom_rapport} généré avec succès")
            
            for format_fichier, chemin in resultats_export.items():
                print(f"  - {format_fichier.upper()} : {chemin}")
                
        except Exception as e:
            print(f"✗ Erreur lors de la génération de {nom_rapport} : {e}")
            résultats[nom_rapport] = {"erreur": str(e)}
    
    # Résumé final
    print("\n" + "=" * 60)
    print("RÉSUMÉ DE LA GÉNÉRATION")
    print("=" * 60)
    
    succes = sum(1 for r in résultats.values() if "erreur" not in r)
    total = len(rapports)
    
    print(f"Rapports générés avec succès : {succes}/{total}")
    
    for nom_rapport, resultats in résultats.items():
        if "erreur" in resultats:
            print(f"✗ {nom_rapport} : ÉCHEC ({resultats['erreur']})")
        else:
            formats = ", ".join(resultats.keys())
            print(f"✓ {nom_rapport} : {formats}")
    
    print(f"\nTous les rapports sont disponibles dans : {output_dir}")
    
    return résultats

if __name__ == "__main__":
    generer_tous_rapports()
