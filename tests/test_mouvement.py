"""Tests des règles de déplacement et de fusion."""

import copy

import pytest

import mouvement

# Ligne de départ, résultat attendu vers la gauche, fusion attendue
CAS = [
    ([0, 0, 0, 2], [2, 0, 0, 0], False),
    ([2, 0, 4, 0], [2, 4, 0, 0], False),
    ([2, 2, 0, 0], [4, 0, 0, 0], True),
    ([2, 0, 0, 2], [4, 0, 0, 0], True),
    ([2, 2, 2, 0], [4, 2, 0, 0], True),
    ([2, 2, 2, 2], [4, 4, 0, 0], True),
    ([4, 2, 2, 0], [4, 4, 0, 0], True),
    ([1024, 1024, 0, 0], [2048, 0, 0, 0], True),
    ([2, 4, 8, 16], [2, 4, 8, 16], False),
]


def transposer(tab):
    """Échange les lignes et les colonnes."""
    return [list(ligne) for ligne in zip(*tab)]


def orienter(ligne, direction):
    """Place la ligne dans une grille, orientée selon la direction testée."""
    if direction in ("droite", "bas"):
        ligne = ligne[::-1]
    tab = [list(ligne) for _ in range(4)]
    return transposer(tab) if direction in ("haut", "bas") else tab


@pytest.mark.parametrize("direction", ["gauche", "droite", "haut", "bas"])
@pytest.mark.parametrize("depart, attendu, fusion_attendue", CAS)
def test_mouvement(direction, depart, attendu, fusion_attendue):
    """Chaque direction applique les mêmes règles."""
    tab = orienter(depart, direction)
    _, fusion = getattr(mouvement, direction)(tab)
    assert tab == orienter(attendu, direction)
    assert fusion is fusion_attendue


@pytest.mark.parametrize("direction", ["gauche", "droite", "haut", "bas"])
def test_grille_bloquee(direction):
    """Une grille pleine sans fusion possible ne bouge pas."""
    tab = [[2, 4, 2, 4], [4, 2, 4, 2], [2, 4, 2, 4], [4, 2, 4, 2]]
    avant = copy.deepcopy(tab)
    assert getattr(mouvement, direction)(tab) == (False, False)
    assert tab == avant
